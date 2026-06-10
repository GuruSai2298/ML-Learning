import streamlit as st
from fpdf import FPDF
from google import genai
from google.genai import types
import json
import copy
import unicodedata
import os
from pydantic import BaseModel
from typing import List, Optional

# ─────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────
# Option 1 – Streamlit Cloud: add to .streamlit/secrets.toml
#   GEMINI_API_KEY = "your_key"
# Option 2 – local dev: export GEMINI_API_KEY="your_key"

def get_api_key():
    if "GEMINI_API_KEY" in st.secrets:
        return st.secrets["GEMINI_API_KEY"]
    key = os.getenv("GEMINI_API_KEY", "")
    if not key:
        st.error(
            "⚠️ No API key found. Set GEMINI_API_KEY in your environment "
            "or .streamlit/secrets.toml"
        )
        st.stop()
    return key

# Initialize the client securely using your helper function
API_KEY = get_api_key()
client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.1-flash-lite"


# ─────────────────────────────────────────────
# PYDANTIC SCHEMAS
# ─────────────────────────────────────────────

class SkillCategory(BaseModel):
    label: str      # e.g. "AI Engineering & Agentic Frameworks"
    skills: str     # e.g. "LangGraph, LangChain, MCP, ..."


class Project(BaseModel):
    Name: str
    Bullets: List[str]
    Environment: str


class Job(BaseModel):
    Company: str
    Location: str
    Role: str
    Dates: str
    Projects: List[Project]


class JDAnalysis(BaseModel):
    role_title: str
    required_skills: List[str]
    nice_to_have: List[str]
    key_responsibilities: List[str]
    years_experience: str
    education: str


class TailoredResponse(BaseModel):
    Summary: str
    Skills: List[SkillCategory]
    Experience: List[Job]
    gaps: List[str]   # skills JD needs but base resume genuinely lacks


class ATSScore(BaseModel):
    overall: int
    ai_ml_depth: int
    keyword_match: int
    agentic_systems: int
    sdlc_workflow: int
    compliance: int
    client_facing: int
    summary: str
    top_gaps: List[str]
    top_strengths: List[str]


# ─────────────────────────────────────────────
# BASE RESUME DATA  — updated from Sai_Gogineni_AI.docx
# ─────────────────────────────────────────────

RESUME_DATA = {
    "Contact": {
        "Name": "SAI GOGINENI",
        "Phone": "+1 (972) 652-0125",
        "Email": "saigogineni1998@gmail.com",
        "LinkedIn": "linkedin.com/in/sai-gogineni-703873168",
        "Location": "Dallas, TX, USA"
    },
    "Summary": (
        "AI Engineer and Software Developer with 6+ years of experience building scalable AI applications, "
        "distributed data platforms, and cloud-native services across financial services and insurance domains. "
        "Specialized in designing and deploying agentic AI systems using LangGraph, Model Context Protocol (MCP), "
        "Retrieval-Augmented Generation (RAG), and Large Language Models (LLMs) to automate complex business workflows. "
        "Experienced in developing multi-agent architectures, conversational AI platforms, enterprise knowledge "
        "retrieval systems, and automated evaluation frameworks for production-grade AI applications. "
        "Strong background in Python development, distributed data processing, API engineering, cloud infrastructure, "
        "and MLOps, with hands-on expertise in FastAPI, Docker, Kubernetes, Azure, AWS, Databricks, and vector databases. "
        "Proven ability to deliver secure, scalable, and enterprise-ready AI solutions that improve operational "
        "efficiency, reduce manual effort, and accelerate decision-making through intelligent automation."
    ),
    "Skills": [
        {
            "label": "Programming Languages",
            "skills": "Python, SQL, PySpark, Bash"
        },
        {
            "label": "AI Engineering & Agentic Frameworks",
            "skills": "LangGraph, LangChain, MCP (Model Context Protocol), Agent-to-Agent (A2A) Workflows, Hugging Face Transformers, Multi-Agent Systems, Tool Calling, Prompt Engineering, Conversational AI"
        },
        {
            "label": "Generative AI & Retrieval Systems",
            "skills": "Retrieval-Augmented Generation (RAG), Hybrid Search, Semantic Search, Pinecone, Semantic Chunking, Embeddings, Reranking, Knowledge Retrieval"
        },
        {
            "label": "AI Evaluation & Observability",
            "skills": "DeepEval, RAGAS, LangSmith, LLM-as-a-Judge, Synthetic Test Generation, Automated Chatbot Testing, Hallucination Detection, Prompt Evaluation, Agent Evaluation, AI Observability"
        },
        {
            "label": "Backend & Application Development",
            "skills": "FastAPI, REST APIs, Async Programming, Microservices Architecture, Docker, Kubernetes, CI/CD, GitHub Actions"
        },
        {
            "label": "Data Engineering & Distributed Systems",
            "skills": "Azure Databricks, Apache Spark, PySpark, Apache Kafka, Apache Airflow, dbt, ETL/ELT Pipelines, Distributed Data Processing"
        },
        {
            "label": "Cloud Platforms & MLOps",
            "skills": "Azure (Azure ML, ADLS Gen2, AKS, Azure VMs), AWS (S3, EC2, EKS, SageMaker), MLflow, Model Deployment, Model Monitoring"
        },
        {
            "label": "Databases & Storage",
            "skills": "Snowflake, SQL Databases, Pinecone (Vector Database)"
        },
    ],
    "Experience": [
        {
            "Company": "Mastercard",
            "Location": "St. Louis, Missouri",
            "Role": "AI Engineer",
            "Dates": "June 2024 - Present",
            "Projects": [
                {
                    "Name": "Fraud Investigation Multi-Agent Platform",
                    "Bullets": [
                        "Developed a multi-agent fraud investigation platform using LangGraph to automate transaction analysis, merchant profiling, evidence collection, and investigation summarization workflows, reducing average analyst investigation time by 60%.",
                        "Integrated LangSmith for real-time production observability of the deployed agent platform — tracing agent runs, monitoring tool-calling latency, tracking token consumption, and alerting on hallucination rate drift, reducing mean time to diagnose agent failures by approximately 50%.",
                        "Designed stateful agent orchestration using LangGraph StateGraph, enabling agents to share investigation context and support multi-step reasoning across complex fraud cases.",
                        "Built specialized agents for transaction analysis, merchant intelligence gathering, evidence collection, and recommendation generation, increasing fraud analyst productivity by 40%.",
                        "Implemented Agent-to-Agent (A2A) communication patterns across the platform, enabling agents to pass structured investigation context between each other, creating a coherent multi-step reasoning chain where each agent built on the findings of the previous one.",
                        "Implemented Model Context Protocol (MCP) integrations, allowing agents to securely access enterprise databases and internal fraud intelligence systems through standardized tool interfaces.",
                        "Developed dynamic tool-calling workflows enabling agents to retrieve transaction history, merchant metadata, risk signals, and previous investigation records in real time.",
                        "Built human-in-the-loop approval workflows allowing fraud analysts to review, modify, and approve AI-generated recommendations before case closure, reducing false-positive fraud escalations by 25%.",
                        "Developed an automated chatbot evaluation framework using DeepEval, synthetic test generation scenarios, golden datasets, and LLM-as-a-Judge methodologies, reducing manual validation effort by over 80% while improving release confidence for production deployments.",
                        "Implemented CI/CD-integrated evaluation pipelines executing hundreds of benchmark conversations during deployment cycles, preventing production regressions.",
                        "Deployed agent services using FastAPI, Docker, Azure Kubernetes Service (AKS), and Azure Databricks, enabling scalable integration with enterprise fraud investigation workflows.",
                    ],
                    "Environment": "Python, LangGraph, LangSmith, MCP, A2A, DeepEval, FastAPI, Docker, AKS, Azure Databricks, MLflow."
                },
                {
                    "Name": "Enterprise Chargeback Resolution Assistant",
                    "Bullets": [
                        "Developed a Retrieval-Augmented Generation (RAG) assistant supporting chargeback dispute investigations by retrieving relevant regulations, merchant agreements, and liability clauses from large-scale knowledge repositories, reducing analyst research time by 55%.",
                        "Designed large-scale document ingestion pipelines using PySpark and Azure Databricks to process regulatory documents, merchant contracts, dispute records, and compliance guidelines for downstream retrieval workflows.",
                        "Implemented semantic chunking and metadata-aware indexing strategies to preserve legal context and improve retrieval quality across complex regulatory and contractual content.",
                        "Built hybrid retrieval architectures combining vector search, metadata filtering, and keyword-based retrieval to increase answer relevance and reduce retrieval noise.",
                        "Developed LangGraph-based workflows orchestrating retrieval, validation, answer generation, and citation generation agents to improve response reliability.",
                        "Integrated Pinecone vector databases and optimized embedding strategies for enterprise-scale document search, reducing retrieval latency by 45% while supporting high-volume concurrent requests.",
                        "Established automated RAG evaluation frameworks using RAGAS, DeepEval, synthetic test generation, and faithfulness scoring to continuously measure retrieval quality, answer grounding, and citation accuracy.",
                        "Developed automated regression testing pipelines for conversational AI releases, reducing production defects identified after release by approximately 40%.",
                        "Implemented PCI-DSS compliant data masking and PII protection workflows before document indexing and retrieval operations, ensuring secure handling of sensitive payment and customer data.",
                        "Containerized and deployed AI services using FastAPI, Docker, Azure Kubernetes Service (AKS), and CI/CD pipelines supporting production-scale workloads.",
                    ],
                    "Environment": "Python, LangGraph, LangChain, RAG, RAGAS, DeepEval, Pinecone, PySpark, FastAPI, Docker, AKS, Azure Databricks, CI/CD (GitHub Actions)."
                }
            ]
        },
        {
            "Company": "Graduate Studies",
            "Location": "University of Memphis, Memphis, TN",
            "Role": "Full-time MS Student — Data Science",
            "Dates": "August 2022 - May 2024",
            "Projects": []
        },
        {
            "Company": "Apex",
            "Location": "Hyderabad, India",
            "Role": "Machine Learning Engineer",
            "Dates": "May 2018 - July 2022",
            "Projects": [
                {
                    "Name": "Claims Data Platform & Predictive Automation",
                    "Bullets": [
                        "Architected an enterprise data lake on AWS S3 and developed PySpark-based ETL pipelines to consolidate policy, claims, and customer data from multiple legacy systems into a unified analytics platform.",
                        "Built scalable batch processing workflows using Apache Spark to process millions of insurance records, reducing data preparation time for downstream analytics and machine learning workloads.",
                        "Developed and deployed predictive claims triage models that automatically prioritized incoming claims for adjuster review, reducing manual processing effort by 25%.",
                        "Orchestrated end-to-end data pipelines using Apache Airflow, achieving 99.9% workflow reliability for daily reporting and model scoring operations.",
                        "Optimized distributed Spark workloads through partitioning strategies, caching, and broadcast joins, reducing batch processing time by 40%.",
                        "Implemented automated data quality validation, schema enforcement, and monitoring frameworks, reducing downstream data quality incidents by approximately 35%.",
                        "Built REST APIs using FastAPI to expose model predictions and claims intelligence services for integration with internal underwriting and operations platforms.",
                        "Developed streaming ingestion pipelines using Apache Kafka to support near real-time processing of policy and claims events across enterprise systems.",
                    ],
                    "Environment": "Python, scikit-learn, Random Forest, PySpark, Apache Spark, Apache Airflow, Apache Kafka, FastAPI, Docker, AWS S3, AWS EC2, AWS EKS."
                },
                {
                    "Name": "Enterprise Feature Store & Risk Analytics Platform",
                    "Bullets": [
                        "Designed and implemented a centralized feature store using Snowflake and dbt to standardize risk indicators and support reusable machine learning features across actuarial and underwriting teams.",
                        "Developed scalable data transformation pipelines to generate customer, claims, and policy risk features consumed by model training and reporting workflows.",
                        "Optimized Snowflake performance using clustering strategies, materialized views, and query tuning techniques, reducing data retrieval times by 60%.",
                        "Built automated feature engineering and data validation workflows to improve consistency and reproducibility across machine learning initiatives.",
                        "Developed risk scoring services using Python and FastAPI, enabling real-time access to actuarial insights through internal business applications.",
                        "Containerized analytics services using Docker and deployed them on AWS infrastructure, improving deployment consistency and operational scalability.",
                        "Implemented role-based access controls, data masking, and governance policies to secure sensitive customer and policyholder information across analytical workloads.",
                        "Collaborated with actuarial, underwriting, and engineering teams to deliver production-ready analytics solutions supporting pricing, risk assessment, and operational decision-making.",
                    ],
                    "Environment": "Python, XGBoost, ARIMA, scikit-learn, Snowflake, dbt, FastAPI, Docker, AWS SageMaker, AWS EKS, PySpark."
                }
            ]
        }
    ],
    "Education": [
        {
            "School": "University of Memphis",
            "Location": "Memphis, TN, USA",
            "Degree": "M.S. in Data Science",
            "Dates": "Full-time MS study (2022-2024)",
            "Coursework": "ML, DL, AI Model Deployment, Cloud Computing, AI Observability, Predictive Analytics."
        },
        {
            "School": "Acharya Nagarjuna University",
            "Location": "Vijayawada, A.P, India",
            "Degree": "B.S. in Computer Science",
            "Dates": "2015-2018",
            "Coursework": "Data Structures & Algorithms, DBMS, Operating Systems, Software Engineering, Embedded Systems."
        }
    ],
    "Certifications": [
        "IBM - Python for Data Science, AI & Development",
        "DeepLearning.AI - Agentic AI"
    ]
}


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def sanitize(text: str) -> str:
    """Normalize unicode to latin-1 safe characters; strip markdown artifacts."""
    text = unicodedata.normalize("NFKD", str(text))
    replacements = {
        "\u2013": "-", "\u2014": "-",
        "\u2019": "'", "\u2018": "'",
        "\u201c": '"', "\u201d": '"',
        "\u2022": "-", "\u00b7": "-",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    text = text.replace("**", "").replace("*", "").replace("`", "")
    text = text.replace("##", "").replace("#", "").replace("$", "")
    text = text.replace("\n", " ").strip()
    return text.encode("latin-1", "ignore").decode("latin-1")


# ─────────────────────────────────────────────
# AI ENGINE — THREE-PASS PIPELINE
# ─────────────────────────────────────────────

def pass1_analyze_jd(client, jd: str) -> Optional[JDAnalysis]:
    """Pass 1: Extract structured requirements from the raw JD text."""
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=f"Analyze this job description and extract structured requirements.\n\nJD:\n{jd}",
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are a precise JD parser. Extract only what is explicitly stated. "
                    "Do not infer or hallucinate. If a field is not mentioned, use an empty list or 'Not specified'."
                ),
                response_mime_type="application/json",
                response_schema=JDAnalysis,
                temperature=0.0
            )
        )
        return JDAnalysis(**json.loads(response.text))
    except Exception as e:
        st.warning(f"JD analysis pass failed: {e}. Proceeding with raw JD text.")
        return None


def pass2_tailor_resume(client, base_data: dict, jd: str, jd_analysis: Optional[JDAnalysis]) -> dict:
    """Pass 2: Surgically augment the base resume to match the JD."""
    structured_jd = ""
    if jd_analysis:
        structured_jd = (
            f"STRUCTURED JD REQUIREMENTS:\n"
            f"Role: {jd_analysis.role_title}\n"
            f"Required Skills: {', '.join(jd_analysis.required_skills)}\n"
            f"Nice-to-Have: {', '.join(jd_analysis.nice_to_have)}\n"
            f"Key Responsibilities:\n" +
            "\n".join(f"- {r}" for r in jd_analysis.key_responsibilities) +
            f"\nYears Experience: {jd_analysis.years_experience}\n\n"
        )

    system_instruction = (
        "You are a precise Resume Augmentation AI. Bridge the gap between the candidate's "
        "base resume and the target JD — without inventing experience.\n\n"

        "RULE 1 — ABSOLUTE PRESERVATION:\n"
        "- Copy all existing bullet points almost verbatim.\n"
        "- Preserve every metric exactly: '60%', '50%', '40%', '55%', '45%', '25%', '80%', '35%', '99.9%'.\n"
        "- In Skills, never delete existing categories or skills. Only append or add new categories.\n"
        "- You may add a new SkillCategory if the JD requires a skill type not in existing categories.\n\n"

        "RULE 2 — SURGICAL INJECTION:\n"
        "- Add at most 1-2 new bullets ONLY to the most recent role (Mastercard).\n"
        "- Do NOT add technologies to older roles (Apex) where they would be anachronistic.\n"
        "- Each injected bullet must describe a plausible, specific action tied to that project.\n"
        "- Only inject skills that are plausibly adjacent to the candidate's actual documented work.\n"
        "- If a JD skill has zero connection to the base resume, add it to 'gaps' — do NOT fabricate.\n\n"

        "RULE 3 — SUMMARY:\n"
        "- Keep the first two sentences of the base summary verbatim.\n"
        "- Rewrite sentences 3-5 only to naturally incorporate the JD's role title and top required skills.\n"
        "- Maximum 5 sentences. No filler phrases.\n\n"

        "RULE 4 — GAPS:\n"
        "- List every JD-required skill genuinely absent from the base resume that cannot be bridged honestly.\n\n"

        "RULE 5 — FORMATTING:\n"
        "- No markdown (**, *, ##, `, $) in any string value.\n"
        "- Output strictly valid JSON matching the schema exactly."
    )

    prompt = (
        f"{structured_jd}"
        f"RAW JD:\n{jd}\n\n"
        f"BASE SUMMARY:\n{base_data['Summary']}\n\n"
        f"BASE SKILLS:\n{json.dumps(base_data['Skills'], indent=2)}\n\n"
        f"BASE EXPERIENCE:\n{json.dumps(base_data['Experience'], indent=2)}"
    )

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json",
                response_schema=TailoredResponse,
                temperature=0.1
            )
        )
        tailored = json.loads(response.text)
        final = copy.deepcopy(base_data)
        final["Summary"]    = tailored["Summary"]
        final["Skills"]     = tailored["Skills"]
        final["Experience"] = tailored["Experience"]
        final["_gaps"]      = tailored.get("gaps", [])
        return final
    except Exception as e:
        st.error(f"Resume tailoring failed: {e}")
        return base_data


def pass3_ats_score(client, tailored_data: dict, jd: str) -> Optional[ATSScore]:
    """Pass 3: Score the tailored resume against the JD."""
    bullet_text = "\n".join(
        b
        for job in tailored_data.get("Experience", [])
        for proj in job.get("Projects", [])
        for b in proj.get("Bullets", [])
    )
    prompt = (
        f"Score this resume against the JD on a 0-100 scale across all dimensions. "
        f"Be critical and realistic — do not inflate scores.\n\n"
        f"JD:\n{jd}\n\n"
        f"RESUME SUMMARY:\n{tailored_data.get('Summary', '')}\n\n"
        f"SKILLS:\n{json.dumps(tailored_data.get('Skills', []), indent=2)}\n\n"
        f"EXPERIENCE BULLETS:\n{bullet_text}"
    )
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are a strict ATS scoring engine. Score each dimension independently "
                    "based only on what is explicitly present. Do not give benefit of the doubt. "
                    "Be specific in gaps and strengths."
                ),
                response_mime_type="application/json",
                response_schema=ATSScore,
                temperature=0.0
            )
        )
        return ATSScore(**json.loads(response.text))
    except Exception as e:
        st.warning(f"ATS scoring pass failed: {e}")
        return None


# ─────────────────────────────────────────────
# PDF GENERATION ENGINE
# ─────────────────────────────────────────────

def generate_pdf(data: dict, company_name: str) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    FONT = "Times"
    SZ   = 11

    def section_header(title: str):
        pdf.ln(4)
        pdf.set_font(FONT, "B", SZ)
        pdf.cell(0, 6, sanitize(title), ln=True)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(1)

    # ── Contact header ──
    contact = data.get("Contact", {})
    pdf.set_font(FONT, "B", SZ + 2)
    pdf.cell(0, 7, sanitize(contact.get("Name", "")), ln=True, align="C")

    pdf.set_font(FONT, "", SZ - 1)
    contact_line = " | ".join(filter(None, [
        contact.get("Phone", ""),
        contact.get("Email", ""),
        contact.get("LinkedIn", ""),
    ]))
    pdf.cell(0, 5, sanitize(contact_line), ln=True, align="C")
    pdf.cell(0, 5, sanitize(contact.get("Location", "")), ln=True, align="C")

    # ── Professional Summary ──
    section_header("PROFESSIONAL SUMMARY")
    pdf.set_font(FONT, "", SZ)
    pdf.multi_cell(0, 5, sanitize(data.get("Summary", "")))

    # ── Technical Skills ──
    section_header("TECHNICAL SKILLS")
    for cat in data.get("Skills", []):
        # Support both dict keys from base data and AI-returned keys
        label  = sanitize(str(cat.get("label",  cat.get("Label",  ""))))
        skills = sanitize(str(cat.get("skills", cat.get("Skills", ""))))
        if label and skills:
            pdf.set_font(FONT, "B", SZ)
            pdf.cell(68, 5, f"{label}:", ln=False)
            pdf.set_font(FONT, "", SZ)
            pdf.multi_cell(0, 5, skills)

    # ── Professional Experience ──
    section_header("PROFESSIONAL EXPERIENCE")
    for job in data.get("Experience", []):
        pdf.ln(2)
        pdf.set_font(FONT, "B", SZ)
        header = sanitize(
            f"{job.get('Role', '')} - {job.get('Company', '')}, "
            f"{job.get('Location', '')}  ({job.get('Dates', '')})"
        )
        pdf.multi_cell(0, 6, header)

        for proj in job.get("Projects", []):
            pdf.ln(1)
            pdf.set_font(FONT, "B", SZ)
            pdf.multi_cell(0, 5, sanitize(f"Project: {proj.get('Name', '')}"))

            pdf.set_font(FONT, "B", SZ)
            pdf.cell(0, 5, "Roles & Responsibilities:", ln=True)

            pdf.set_font(FONT, "", SZ)
            for bullet in proj.get("Bullets", []):
                pdf.multi_cell(0, 5, sanitize(f"- {bullet}"))

            env = proj.get("Environment", "")
            if env:
                pdf.set_font(FONT, "I", SZ - 1)
                pdf.multi_cell(0, 5, sanitize(f"Environment: {env}"))
            pdf.ln(1)

    # ── Education ──
    section_header("EDUCATION")
    for edu in data.get("Education", []):
        pdf.ln(2)
        pdf.set_font(FONT, "B", SZ)
        pdf.multi_cell(0, 6, sanitize(f"{edu.get('School', '')} — {edu.get('Location', '')}"))
        pdf.set_font(FONT, "", SZ)
        pdf.cell(0, 5, sanitize(f"{edu.get('Degree', '')} | {edu.get('Dates', '')}"), ln=True)
        if edu.get("Coursework"):
            pdf.set_font(FONT, "I", SZ - 1)
            pdf.multi_cell(0, 5, sanitize(f"Relevant Courses: {edu.get('Coursework', '')}"))

    # ── Certifications ──
    certs = data.get("Certifications", [])
    if certs:
        section_header("CERTIFICATIONS")
        pdf.set_font(FONT, "", SZ)
        for cert in certs:
            pdf.multi_cell(0, 5, sanitize(f"- {cert}"))

    output = pdf.output()
    # FPDF2 >= 2.5 returns bytearray; older versions return str.
    # bytes(bytearray) works directly; bytes(str) requires an encoding arg.
    if isinstance(output, (bytes, bytearray)):
        return bytes(output)
    return output.encode("latin-1")


# ─────────────────────────────────────────────
# ATS BADGE HELPER
# ─────────────────────────────────────────────

def ats_badge(score: int) -> str:
    if score >= 88:
        return f"🟢 {score}/100 — Very strong match"
    elif score >= 75:
        return f"🟡 {score}/100 — Strong match"
    elif score >= 60:
        return f"🟠 {score}/100 — Moderate match"
    else:
        return f"🔴 {score}/100 — Weak match"


# ─────────────────────────────────────────────
# TOOL: RESUME TAILOR
# ─────────────────────────────────────────────

def tool_resume_editor():
    st.subheader("Resume Tailor")
    st.caption(
        "Paste a JD -> AI surgically augments your resume -> "
        "download the tailored PDF with an ATS score preview."
    )

    # Initialise session state keys so results survive download-button reruns
    for key in ("resume_pdf_bytes", "resume_ats", "resume_gaps", "resume_company"):
        if key not in st.session_state:
            st.session_state[key] = None

    jd      = st.text_area("Paste the Job Description:", height=220,
                            placeholder="Paste the full JD text here...")
    company = st.text_input("Company name (used for the filename):",
                            placeholder="e.g. Google, NTT DATA, TCS")

    if st.button("Tailor Resume & Score", type="primary", use_container_width=True):
        if not jd.strip():
            st.warning("Please paste a job description first.")
            return
        if not company.strip():
            st.warning("Please enter the company name.")
            return

        # Clear previous run
        st.session_state.resume_pdf_bytes = None
        st.session_state.resume_ats       = None
        st.session_state.resume_gaps      = None
        st.session_state.resume_company   = company

        client = genai.Client(api_key=get_api_key())

        # Pass 1 - Analyze JD
        with st.status("Pass 1 of 3 - Analyzing JD requirements...", expanded=False):
            jd_analysis = pass1_analyze_jd(client, jd)
            if jd_analysis:
                st.write(f"**Role detected:** {jd_analysis.role_title}")
                st.write(f"**Required skills found:** {len(jd_analysis.required_skills)}")
                st.write(f"**Nice-to-haves found:** {len(jd_analysis.nice_to_have)}")

        # Pass 2 - Tailor Resume
        with st.status("Pass 2 of 3 - Augmenting resume...", expanded=False):
            tailored = pass2_tailor_resume(client, RESUME_DATA, jd, jd_analysis)
            st.write("Resume augmented.")

        # Pass 3 - ATS Score
        with st.status("Pass 3 of 3 - Scoring tailored resume...", expanded=False):
            ats = pass3_ats_score(client, tailored, jd)
            if ats:
                st.write(f"Score: {ats.overall}/100")

        # Generate PDF once and cache bytes in session_state
        pdf_bytes = generate_pdf(tailored, company)

        st.session_state.resume_pdf_bytes = pdf_bytes
        st.session_state.resume_ats       = ats
        st.session_state.resume_gaps      = tailored.get("_gaps", [])
        st.session_state.resume_company   = company

    # Render results block - lives OUTSIDE the button block so it
    # re-renders on every rerun (including download-button clicks)
    # as long as session_state holds the data.
    if st.session_state.resume_pdf_bytes is not None:
        ats     = st.session_state.resume_ats
        gaps    = st.session_state.resume_gaps or []
        company_label = st.session_state.resume_company or "Company"

        st.divider()

        if ats:
            st.markdown(f"### ATS Score: {ats_badge(ats.overall)}")
            c1, c2, c3 = st.columns(3)
            dims = [
                ("AI/ML Depth",     ats.ai_ml_depth),
                ("Keyword Match",   ats.keyword_match),
                ("Agentic Systems", ats.agentic_systems),
                ("SDLC / Workflow", ats.sdlc_workflow),
                ("Compliance",      ats.compliance),
                ("Client-facing",   ats.client_facing),
            ]
            for i, (lbl, val) in enumerate(dims):
                [c1, c2, c3][i % 3].metric(lbl, f"{val}/100")
            st.caption(ats.summary)

            if ats.top_strengths:
                with st.expander("Top Strengths"):
                    for s in ats.top_strengths:
                        st.write(f"- {s}")
            if ats.top_gaps:
                with st.expander("Remaining Gaps - prepare interview answers for these"):
                    for g in ats.top_gaps:
                        st.write(f"- {g}")

        if gaps:
            with st.expander("Skills not bridged - not in your base experience, not added to resume"):
                for g in gaps:
                    st.write(f"- {g}")

        st.divider()

        # Download button triggers a rerun but session_state keeps results alive
        st.download_button(
            label=f"Download Tailored Resume - {company_label}",
            data=st.session_state.resume_pdf_bytes,
            file_name=f"Sai_Gogineni_Resume_{company_label.replace(' ', '_')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )

# ─────────────────────────────────────────────
# TOOL: COVER LETTER
# ─────────────────────────────────────────────

def tool_cover_letter():
    st.subheader("Cover Letter Generator")
    jd      = st.text_area("Paste the Job Description:", height=180)
    company = st.text_input("Company name:")
    role    = st.text_input("Role title:")

    if st.button("Generate Cover Letter", type="primary", use_container_width=True):
        if not jd.strip() or not company.strip():
            st.warning("Please fill in both the JD and company name.")
            return

        client = genai.Client(api_key=get_api_key())
        with st.spinner("Drafting cover letter..."):
            bullet_highlights = "\n".join(
                f"- {b}"
                for job in RESUME_DATA["Experience"]
                for proj in job.get("Projects", [])
                for b in proj.get("Bullets", [])[:2]
            )
            prompt = (
                f"Write a concise, professional cover letter for {RESUME_DATA['Contact']['Name']} "
                f"applying for the {role} role at {company}.\n\n"
                f"Candidate background:\n{RESUME_DATA['Summary']}\n\n"
                f"Key achievements:\n{bullet_highlights}\n\n"
                f"Target JD:\n{jd}\n\n"
                "Instructions: 3 paragraphs max. Opening references the specific role and company. "
                "Middle maps 2-3 candidate achievements directly to JD requirements, using metrics. "
                "Closing is a confident call to action. No filler. Plain text only."
            )
            resp = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.3)
            )

        st.text_area("Your Cover Letter:", value=resp.text, height=320)
        st.download_button(
            "⬇️ Download as .txt",
            data=resp.text.encode(),
            file_name=f"Cover_Letter_{company.replace(' ', '_')}.txt",
            mime="text/plain"
        )


# ─────────────────────────────────────────────
# TOOL: EMAIL GENERATOR
# ─────────────────────────────────────────────

def tool_email_generator():
    st.subheader("Professional Email Generator")
    email_type     = st.selectbox("Email type:", [
        "Recruiter Cold Outreach",
        "Follow-up After Application",
        "Follow-up After Interview",
        "Networking Request"
    ])
    recruiter_name = st.text_input("Recruiter / Contact name (optional):", placeholder="e.g. Sarah")
    company        = st.text_input("Company name:")
    role           = st.text_input("Role title:")
    context        = st.text_area("Any extra context (optional):", height=80,
                                  placeholder="e.g. Referred by John Smith, applied 2 weeks ago")

    if st.button("Generate Email", type="primary", use_container_width=True):
        if not company.strip() or not role.strip():
            st.warning("Please fill in company and role.")
            return

        client = genai.Client(api_key=get_api_key())
        with st.spinner("Drafting email..."):
            prompt = (
                f"Write a {email_type} email from {RESUME_DATA['Contact']['Name']} "
                f"to {'recruiter ' + recruiter_name if recruiter_name else 'a recruiter'} "
                f"at {company} regarding the {role} role.\n\n"
                f"Sender background: {RESUME_DATA['Summary'][:350]}\n"
                f"Extra context: {context or 'None'}\n\n"
                "Instructions: Subject line + body. Max 150 words in body. "
                "Professional but warm. Include one specific metric. Clear call to action. "
                "Plain text only, no markdown."
            )
            resp = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.4)
            )

        lines   = resp.text.strip().split("\n", 2)
        subject = lines[0].replace("Subject:", "").strip() if lines else ""
        body    = "\n".join(lines[1:]).strip() if len(lines) > 1 else resp.text

        st.text_input("Subject:", value=subject)
        st.text_area("Body:", value=body, height=220)
        st.download_button(
            "⬇️ Copy as .txt",
            data=f"Subject: {subject}\n\n{body}".encode(),
            file_name=f"Email_{company.replace(' ', '_')}.txt",
            mime="text/plain"
        )


# ─────────────────────────────────────────────
# TOOL: ATS CHECKER (standalone)
# ─────────────────────────────────────────────

def tool_ats_checker():
    st.subheader("ATS Checker")
    st.caption("Paste any resume draft + JD to get an instant ATS score without generating a PDF.")
    resume_text = st.text_area("Paste resume text:", height=200)
    jd          = st.text_area("Paste Job Description:", height=180)

    if st.button("Score Now", type="primary", use_container_width=True):
        if not resume_text.strip() or not jd.strip():
            st.warning("Both fields are required.")
            return

        client = genai.Client(api_key=get_api_key())
        with st.spinner("Scoring..."):
            mock = {"Summary": resume_text, "Skills": [], "Experience": []}
            ats  = pass3_ats_score(client, mock, jd)

        if ats:
            st.markdown(f"### {ats_badge(ats.overall)}")
            c1, c2, c3 = st.columns(3)
            dims = [
                ("AI/ML Depth",     ats.ai_ml_depth),
                ("Keyword Match",   ats.keyword_match),
                ("Agentic Systems", ats.agentic_systems),
                ("SDLC/Workflow",   ats.sdlc_workflow),
                ("Compliance",      ats.compliance),
                ("Client-facing",   ats.client_facing),
            ]
            for i, (lbl, val) in enumerate(dims):
                [c1, c2, c3][i % 3].metric(lbl, f"{val}/100")
            st.caption(ats.summary)
            if ats.top_strengths:
                with st.expander("✅ Strengths"):
                    for s in ats.top_strengths: st.write(f"• {s}")
            if ats.top_gaps:
                with st.expander("⚠️ Gaps"):
                    for g in ats.top_gaps: st.write(f"• {g}")


# ─────────────────────────────────────────────
# MAIN APP
# ─────────────────────────────────────────────

TOOLS = {
    "Resume":      "📄 Resume Tailor",
    "CoverLetter": "✉️ Cover Letter",
    "Email":       "📧 Email Generator",
    "ATS":         "📊 ATS Checker",
}

def main():
    st.set_page_config(
        page_title="AI Career Command Center",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="collapsed"
    )

    st.title("🚀 AI Career Command Center")
    st.caption("Powered by Gemini 3.1 Flash-Lite  ·  Built for Sai Gogineni")

    if "active_tool" not in st.session_state:
        st.session_state.active_tool = "Resume"

    cols = st.columns(len(TOOLS))
    for col, (key, label) in zip(cols, TOOLS.items()):
        is_active = st.session_state.active_tool == key
        if col.button(
            label,
            use_container_width=True,
            type="primary" if is_active else "secondary"
        ):
            st.session_state.active_tool = key
            st.rerun()

    st.divider()

    tool = st.session_state.active_tool
    if tool == "Resume":
        tool_resume_editor()
    elif tool == "CoverLetter":
        tool_cover_letter()
    elif tool == "Email":
        tool_email_generator()
    elif tool == "ATS":
        tool_ats_checker()


if __name__ == "__main__":
    main()

