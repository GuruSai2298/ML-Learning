"""Submit the saved VRR Parking visitor registration once per scheduled run."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from datetime import datetime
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


def submit_registration(dry_run: bool = False, scheduled_run: bool = False) -> None:
    if scheduled_run and not dry_run and datetime.now(ZoneInfo("America/Chicago")).hour != 18:
        print("Skipping scheduled run: current Central Time hour is not 6 PM.", flush=True)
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
            if dry_run:
                log_result("Dry run passed: form was filled and ready; nothing was submitted.")
                print("Dry run passed; no registration was submitted.", flush=True)
                return
            submit_button.click()
            page.wait_for_timeout(5000)
            body_text = page.locator("body").inner_text(timeout=10000).lower()
            if any(marker in body_text for marker in ("successfully submitted", "request submitted", "thank you", "registration successful")):
                log_result("Submission confirmed by the site.")
            elif any(marker in body_text for marker in ("error", "invalid", "unable to", "already registered", "not allowed")):
                log_result("VRR displayed a possible rejection or validation message. Review the workflow log and site response.")
            else:
                log_result("Submit clicked, but site confirmation was unclear. Check VRR before retrying.")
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
