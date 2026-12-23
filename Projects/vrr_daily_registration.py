"""Submit the saved VRR Parking visitor registration once per scheduled run."""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from datetime import datetime
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

DATA_DIR = Path.home() / "AppData" / "Local" / "VRRRegistration"
CONFIG_PATH = DATA_DIR / "vrr_registration.json"
STATE_PATH = Path(os.getenv("RUNNER_TEMP", str(DATA_DIR))) / "browser_state"
LOG_PATH = DATA_DIR / "registration.log"
REGISTRATION_URL = "https://app.vrrparking.com/visitors"


def load_config() -> dict[str, str]:
    secret_json = os.getenv("VRR_REGISTRATION_JSON")
    if secret_json:
        details = json.loads(secret_json)
        required = {
            "apartment", "license_plate", "vehicle_make", "vehicle_model",
            "resident_name", "unit_number", "visitor_name", "visitor_email",
        }
        missing = required.difference(details)
        if missing:
            raise ValueError(f"VRR_REGISTRATION_JSON is missing keys: {', '.join(sorted(missing))}")
        return {key: str(details[key]) for key in required}
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f"Local registration details are missing: {CONFIG_PATH}")
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def log_result(message: str) -> None:
    print(message, flush=True)
    if os.getenv("GITHUB_ACTIONS") == "true":
        return
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    with LOG_PATH.open("a", encoding="utf-8") as log_file:
        log_file.write(f"{timestamp} {message}\n")


def redact_registration_data(text: str, details: dict[str, str]) -> str:
    """Remove submitted values before writing site text to public Actions logs."""
    for value in sorted(details.values(), key=len, reverse=True):
        if value:
            text = text.replace(value, "[REDACTED]")
            text = text.replace(value.lower(), "[REDACTED]")
            text = text.replace(value.upper(), "[REDACTED]")
    return " ".join(text.split())[:1200]


def submit_registration(dry_run: bool = False, scheduled_run: bool = False) -> None:
    if scheduled_run and not dry_run:
        central_now = datetime.now(ZoneInfo("America/Chicago"))
        if not 18 <= central_now.hour <= 23:
            print(
                f"Skipping scheduled run at {central_now:%Y-%m-%d %H:%M %Z}: "
                "the 6 PM-to-midnight Central submission window is closed.",
                flush=True,
            )
            return
    details = load_config()
    # GitHub-hosted runners start with an empty home directory, so create the
    # whole parent tree before Playwright initializes its persistent profile.
    STATE_PATH.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        context = playwright.chromium.launch_persistent_context(
            user_data_dir=str(STATE_PATH),
            headless=True,
        )
        page = context.pages[0] if context.pages else context.new_page()
        try:
            page.goto(REGISTRATION_URL, wait_until="domcontentloaded", timeout=45000)
            apartment = page.get_by_placeholder("Enter Apartment Name")
            apartment.fill(details["apartment"])
            page.get_by_text(details["apartment"], exact=True).click(timeout=15000)

            plates = page.get_by_placeholder("e.g. XXXX")
            plates.nth(0).fill(details["license_plate"])
            plates.nth(1).fill(details["license_plate"])
            page.get_by_placeholder("e.g. BMW").fill(details["vehicle_make"])
            page.get_by_placeholder("e.g. Model X").fill(details["vehicle_model"])
            john_fields = page.get_by_placeholder("e.g. John")
            john_fields.nth(0).fill(details["resident_name"])
            page.get_by_placeholder("e.g. A-2").fill(details["unit_number"])
            john_fields.nth(1).fill(details["visitor_name"])
            page.get_by_placeholder("e.g. john.doe@email.com").fill(details["visitor_email"])
            submit_button = page.get_by_role("button", name="Submit request")
            submit_button.wait_for(state="visible", timeout=15000)
            if submit_button.is_disabled():
                raise RuntimeError("The submit button is disabled; the form is incomplete.")

            # This first button only validates the form and loads the parking
            # agreement; the actual visitor record is posted by the next step.
            submit_button.click()
            agreement_title = page.get_by_text("Parking Pass Agreement", exact=True)
            agreement_title.wait_for(state="visible", timeout=30000)

            agreement_copy = page.locator("body").inner_text(timeout=10000)
            if "I agree to the above Pass Expiration Date and Parking Rules" not in agreement_copy:
                raise RuntimeError("VRR agreement checkbox text was not found; stopped before final submission.")

            pay_button = page.get_by_role("button", name=re.compile(r"^\s*Pay\s+\$", re.IGNORECASE))
            if pay_button.count() and pay_button.first.is_visible():
                payment_label = redact_registration_data(pay_button.first.inner_text(), details)
                if dry_run:
                    log_result(f"Dry run reached VRR agreement. This pass requires payment ({payment_label}); no payment or permit was submitted.")
                    return
                raise RuntimeError(
                    f"VRR requires payment ({payment_label}). The workflow stopped before payment; "
                    "no payment or final permit submission was initiated."
                )

            final_submit = page.get_by_role("button", name=re.compile(r"^\s*Submit\s*$", re.IGNORECASE))
            final_submit.wait_for(state="visible", timeout=15000)
            if dry_run:
                log_result("Dry run passed through the VRR agreement screen. No agreement was accepted and no permit was submitted.")
                return

            # Explicitly authorized by the user. VRR renders a checkbox for
            # the pass expiry and parking rules before enabling final Submit.
            agreement_checkbox = page.locator('input[type="checkbox"]:visible').first
            agreement_checkbox.check()
            final_submit.wait_for(state="visible", timeout=10000)
            if final_submit.is_disabled():
                raise RuntimeError("The final VRR submit button remained disabled after agreement consent.")

            visitor_api_response = None
            with page.expect_response(
                lambda response: (
                    response.request.method.upper() == "POST"
                    and urlsplit(response.url).path.rstrip("/").endswith("/v1/public/visitors")
                ),
                timeout=30000,
            ) as response_info:
                final_submit.click()
            visitor_api_response = response_info.value

            try:
                api_payload = visitor_api_response.json()
            except Exception:
                api_payload = None

            if not 200 <= visitor_api_response.status < 300:
                raise RuntimeError(
                    f"VRR visitor API returned HTTP {visitor_api_response.status}; "
                    "the registration was not confirmed. Check the VRR portal before retrying."
                )

            if isinstance(api_payload, dict) and api_payload.get("require_payment") is True:
                payment_url = str(api_payload.get("payment_url") or "")
                parsed_payment_url = urlsplit(payment_url)
                safe_payment_target = (
                    f"{parsed_payment_url.hostname}{parsed_payment_url.path}"
                    if parsed_payment_url.hostname
                    else "payment URL returned"
                )
                raise RuntimeError(
                    "VRR returned a payment-required response after final submission "
                    f"(HTTP {visitor_api_response.status}; {safe_payment_target}). "
                    "No payment was initiated. Check the VRR portal before retrying."
                )

            response_data = api_payload.get("data") if isinstance(api_payload, dict) else None
            if response_data:
                # The public VRR client marks a registration successful when
                # the POST response has truthy `data`; its confirmation UI can
                # remain hidden in headless mode, so do not equate that UI
                # quirk with a failed registration or trigger a duplicate.
                confirmation = page.locator("app-visitor-confirm-box")
                confirmation_visible = confirmation.is_visible()
                log_result(
                    f"VRR accepted the registration API request (HTTP {visitor_api_response.status}; "
                    f"response data present; confirmation panel {'visible' if confirmation_visible else 'not visible'}). "
                    "Do not retry automatically. Verify the permit in VRR; email delivery is separate."
                )
            else:
                payload_keys = (
                    ", ".join(sorted(str(key) for key in api_payload.keys()))
                    if isinstance(api_payload, dict)
                    else "non-JSON or non-object response"
                )
                response_message = ""
                if isinstance(api_payload, dict):
                    response_message = redact_registration_data(
                        str(api_payload.get("message") or api_payload.get("error") or ""),
                        details,
                    )
                current_url = urlsplit(page.url)
                raise RuntimeError(
                    "VRR returned HTTP "
                    f"{visitor_api_response.status} but no registration data (response: {payload_keys}). "
                    f"Message: {response_message or '[none]'}. Current page: "
                    f"{current_url.hostname or '[unknown]'}{current_url.path}. "
                    "The result is ambiguous; check the VRR portal before any retry to avoid a duplicate."
                )
        except (PlaywrightTimeoutError, RuntimeError, OSError) as exc:
            log_result(f"Registration failed before confirmed submission: {type(exc).__name__}: {exc}")
            raise
        finally:
            context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="fill the form but do not submit it")
    parser.add_argument("--scheduled-run", action="store_true", help="submit only during the 6 PM Central hour")
    args = parser.parse_args()
    submit_registration(dry_run=args.dry_run, scheduled_run=args.scheduled_run)
