import streamlit as st
from fpdf import FPDF
from google import genai
from google.genai import types
import json
import copy
from pydantic import BaseModel
from typing import List

# --- API CONFIGURATION ---
# IMPORTANT: Replace with your actual Gemini API Key
API_KEY = "AIzaSyDN-eUD1dD3DnyM3sU54bqi2QlPSb0JvmE"
client = genai.Client(api_key=API_KEY)
model_name = "gemini-3.1-flash-lite"

# --- PYDANTIC SCHEMAS (The Contract) ---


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


class SkillsData(BaseModel):
    Languages: str
    Data_Engineering: str
    GenAI: str
    Machine_Learning: str
    Cloud: str
    Databases: str
    Version_Control: str


class TailoredResponse(BaseModel):
    Summary: str
    Skills: SkillsData
    Experience: List[Job]

# --- AI LOGIC ENGINE ---


def ai_tailor_logic(base_data, job_description):
    system_instruction = (
        "You are a strict Resume Augmentation AI. Your purpose is to bridge the gap between the user's Base Resume and the Target JD without destroying the original data. "

        "\n\nDIRECTIVE 1: ABSOLUTE PRESERVATION (The Anchor)"
        "\n- You MUST copy the existing bullet points almost exactly as they are."
        "\n- You MUST retain EVERY single metric: '50TB', '40%', '25%', '35%', '99.9%', '60%', '15%'."
        "\n- You MUST retain the core identity of the ML projects (PySpark, Llama 3, Azure Databricks, Random Forest, XGBoost)."
        "\n- In the Skills section, DO NOT delete original skills. Only APPEND new ones."

        "\n\nDIRECTIVE 2: SURGICAL INJECTION (The Augment)"
        "\n- To match the JD, you may ADD to the end of existing bullets or insert 1-2 new, highly specific bullets per project."
        "\n- Strategically inject JD keywords (e.g., React, TypeScript, Go, API Integration, Simulation Testing) into these logical additions."
        "\n- Add the required JD technologies to the CORRECT categories in the Skills matrix (e.g., React/TypeScript under Languages or Web, NOT GenAI)."
        "\n- Synthesize these additions into the Professional Summary seamlessly."

        "\n\nDIRECTIVE 3: FORMATTING"
        "\n- DO NOT use markdown formatting characters, asterisks, or LaTeX strings (e.g., write 'A/B Testing' directly)."
        "\n- Output strictly valid JSON matching the exact schema."
    )

    prompt = f"Target Job Description:\n{job_description}\n\nBase Summary:\n{base_data['Summary']}\n\nBase Skills:\n{base_data['Skills']}\n\nBase Experience:\n{base_data['Experience']}"

    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json",
                response_schema=TailoredResponse,
                temperature=0.1  # Hyper-deterministic to prevent hallucination
            )
        )

        tailored_parts = json.loads(response.text)

        # Stitching the newly synchronized data back into the Base Truth
        final_data = copy.deepcopy(base_data)
        final_data["Summary"] = tailored_parts["Summary"]
        final_data["Skills"] = tailored_parts["Skills"]
        final_data["Experience"] = tailored_parts["Experience"]

        return final_data

    except Exception as e:
        st.error(f"AI Schema Error: {e}")
        return base_data


# --- THE BASE TRUTH ---
RESUME_DATA = {
    "Contact": {
        "Name": "SAI GOGINENI",
        "Phone": "+1 (972) 652-0125",
        "Email": "saigogineni1998@gmail.com",
        "Location": "Dallas, TX, USA"
    },
    "Summary": "Results-driven Data Scientist and Machine Learning Engineer with 6+ years of experience in designing end-to-end machine learning systems, from foundational data infrastructure to advanced predictive modeling and Generative AI applications. Built scalable ETL pipelines, feature stores, and predictive risk models in the insurance sector before advancing into the payments domain as a Data Scientist. Specialized in leveraging multi-cloud environments (Azure and AWS) to perform complex exploratory data analysis, manage model life cycles, and train custom Large Language Models (LLMs). Proven ability to architect and deploy highly accurate Retrieval-Augmented Generation (RAG) systems and autonomous AI agents using the Model Context Protocol (MCP) to solve complex, high-impact business challenges.",
    "Skills": {
        "Languages": "Python, SQL, PySpark, Scala, Bash",
        "Data_Engineering": "Azure Databricks, AWS EMR, Apache Spark, Apache Kafka, Apache Airflow, dbt",
        "GenAI": "Llama 3, LangChain, LangGraph, Hugging Face, MCP, RAG Architectures, PEFT/LORA",
        "Machine_Learning": "PyTorch, XGBoost, scikit-learn, Random Forest, NER, ARIMA, Hypothesis Testing (ANOVA, A/B Testing)",
        "Cloud": "Azure (Azure ML, ADLS Gen2, AKS, Azure VMs), AWS (S3, SageMaker, EKS, EC2), MLflow, FastAPI, Docker, Kubernetes",
        "Databases": "Snowflake, Pinecone (Vector DB), Relational SQL Databases",
        "Version_Control": "Git, GitHub, GitHub Actions"
    },
    "Experience": [
        {
            "Company": "Mastercard",
            "Location": "St. Louis, Missouri",
            "Role": "Data Scientist",
            "Dates": "June 2024 - Present",
            "Projects": [
                {
                    "Name": "Large-Scale LLM Fraud Investigation Agent",
                    "Bullets": [
                        "Developed an LLM-powered Agent using Llama 3 to synthesize complex merchant transaction graphs and generate natural language fraud investigation summaries for human analysts.",
                        "Performed deep exploratory data analysis (EDA) and feature engineering on over 50TB of historical payment logs using PySpark on Azure Databricks to identify novel fraud patterns for model training.",
                        "Fine-tuned open-weight foundational models using PEFT/LORA on the Databricks-curated fraud narratives, leveraging MLflow for experiment tracking, improving domain-specific explanation accuracy and reducing hallucination by over 40%.",
                        "Architected an agentic workflow using LangGraph and implemented the Model Context Protocol (MCP) to standardize tool calling and autonomously query internal SQL databases, securely retrieving real-time context on flagged cross-border transactions.",
                        "Conducted comprehensive A/B testing of the LLM-generated summaries against human investigator baselines, statistically proving a 25% reduction in false-positive fraud escalations.",
                        "Productized the LLM agent by deploying it via FastAPI, establishing direct real-time integration with the anomaly detection engine to empower human-in-the-loop reviewers with instant fraud summaries."
                    ],
                    "Environment": "PySpark, Python, PyTorch, Llama 3, Hugging Face, LangGraph, A/B Testing, Azure ML, Azure Databricks, MLflow, FastAPI."
                },
                {
                    "Name": "Distributed RAG System for Chargeback Dispute Resolution",
                    "Bullets": [
                        "Spearheaded a Retrieval-Augmented Generation (RAG) system to automate the extraction of key liability clauses from unstructured chargeback dispute documents and merchant contracts.",
                        "Engineered complex NLP pipelines using PySpark to perform large scale OCR, text parsing, and optimized semantic chunking of millions of historical regulatory PDFs across an Azure Databricks cluster.",
                        "Designed the vector search and retrieval architecture utilizing Pinecone (Vector DB), fine-tuning the embedding models to capture complex legal semantics and improving analyst resolution speed by 35%.",
                        "Evaluated RAG pipeline performance using the RAGAS framework, systematically measuring context precision and answer relevance to refine the retrieval algorithms.",
                        "Enforced strict PCI-DSS data masking protocols utilizing NER models within the PySpark pipeline before routing any sensitive cardholder data to the embedding APIs.",
                        "Led the production deployment of the RAG models, containerizing the inference application using Docker and Azure Kubernetes Service (AKS) to expose a resilient REST API for the global dashboard."
                    ],
                    "Environment": "PySpark, Python, LangChain, OpenAI API, Pinecone, Docker, AKS, NLP, Azure Databricks."
                }
            ]
        },
        {
            "Company": "Apex",
            "Location": "Hyderabad, India",
            "Role": "Machine Learning Engineer",
            "Dates": "May 2018 - July 2022",
            "Projects": [
                {
                    "Name": "Predictive Claims Triage & Data Lake Infrastructure",
                    "Bullets": [
                        "Architected an enterprise-grade data lake utilizing AWS S3 alongside PySpark ETL pipelines to consolidate legacy policy data, laying the foundation for the company's first machine learning initiatives.",
                        "Trained and deployed a Random Forest classification model using scikit-learn to automatically triage incoming insurance claims, reducing manual adjuster review time by 25%.",
                        "Orchestrated complex data workflows and dependency management using Apache Airflow deployed on AWS EC2, achieving 99.9% pipeline reliability for daily actuarial reporting.",
                        "Optimized PySpark job performance by implementing strategic data partitioning and broadcast joins, reducing batch processing time for massive claims datasets by 40%.",
                        "Established robust data quality checks and schema validation frameworks within the pipeline to ensure the machine learning models were trained on highly accurate, compliant data.",
                        "Introduced streaming ingestion capabilities using Apache Kafka for real-time policy quoting telemetry, bridging the gap between historical batch modeling and real-time predictions."
                    ],
                    "Environment": "Python, scikit-learn, Random Forest, PySpark, Apache Airflow, AWS (S3, EC2), Apache Kafka."
                },
                {
                    "Name": "Actuarial Risk Modeling Feature Store & Premium Forecasting",
                    "Bullets": [
                        "Developed a Gradient Boosting (XGBoost) risk assessment model to predict policyholder churn and loss-run probability, equipping actuaries with data to improve pricing accuracy by 15%.",
                        "Designed and implemented a centralized feature store in Snowflake using dbt to serve pre-calculated actuarial risk indicators directly to AWS SageMaker machine learning training pipelines.",
                        "Tuned Snowflake warehouse performance by utilizing clustering keys and materialized views, reducing data retrieval times for policy pricing algorithms by 60%.",
                        "Applied Time Series Forecasting (ARIMA) algorithms to predict seasonal claim volume surges, enabling proactive resource allocation for the customer service center.",
                        "Conducted rigorous A/B testing and statistical hypothesis testing (ANOVA) to evaluate the financial impact of new machine learning-driven premium adjustments against legacy pricing.",
                        "Containerized the actuarial risk scoring models using Docker and deployed them as REST APIs via FastAPI to integrate seamlessly with the internal underwriter dashboard via AWS EKS (Elastic Kubernetes Service).",
                        "Implemented role-based access control (RBAC) and dynamic data masking within Snowflake to secure sensitive customer PII and medical history data during model training phases."
                    ],
                    "Environment": "Python, XGBoost, ARIMA, scikit-learn, FastAPI, Docker, Snowflake, dbt, AWS (SageMaker, EKS)."
                }
            ]
        }
    ],
    "Education": [
        {
            "School": "University of Memphis",
            "Location": "Memphis, TN, USA",
            "Degree": "Master's in data science",
            "Dates": "Full-time MS study (2022-2024)",
            "Coursework": "ML, DL, AI Model Deployment, Cloud Computing, AI Observability, Predictive Analytics."
        },
        {
            "School": "Acharya Nagarjuna University",
            "Location": "Vijayawada, A.P, India",
            "Degree": "Bachelor's in computer science",
            "Dates": "2015-2018",
            "Coursework": "Data Structures & Algorithms, DBMS, Operating Systems, Software Engineering, Embedded Systems."
        }
    ]
}

# --- PDF GENERATION ENGINE ---


def generate_resume_pdf(data, company_name):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # STRICT REQUIREMENT: Times New Roman, Size 11 applied universally.
    FONT_FAM = "Times"
    BASE_SIZE = 11

    # Header: Name (Bold)
    pdf.set_font(FONT_FAM, 'B', BASE_SIZE)
    pdf.cell(0, 6, data.get("Contact", {}).get("Name", ""), ln=True, align='C')

    # Contact Line
    pdf.set_font(FONT_FAM, '', BASE_SIZE)
    contact = data.get("Contact", {})
    contact_str = f"{contact.get('Phone', '')} | {contact.get('Email', '')} | {contact.get('Location', '')}"
    pdf.cell(0, 5, contact_str, ln=True, align='C')

    # Professional Summary
    pdf.ln(4)
    pdf.set_font(FONT_FAM, 'B', BASE_SIZE)
    pdf.cell(0, 6, "PROFESSIONAL SUMMARY", ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.set_font(FONT_FAM, '', BASE_SIZE)
    pdf.multi_cell(0, 5, data.get("Summary", ""))

    # Technical Skills
    pdf.ln(4)
    pdf.set_font(FONT_FAM, 'B', BASE_SIZE)
    pdf.cell(0, 6, "TECHNICAL SKILLS", ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())

    skills = data.get("Skills", {})
    display_mapping = {
        "Languages": skills.get("Languages", ""),
        "Data Engineering & Big Data": skills.get("Data_Engineering", ""),
        "Generative AI & LLMs": skills.get("GenAI", ""),
        "ML & Statistical Modeling": skills.get("Machine_Learning", ""),
        "Cloud Platforms & Deployment": skills.get("Cloud", ""),
        "Databases & Storage": skills.get("Databases", ""),
        "Version Control": skills.get("Version_Control", "")
    }

    for category, skill_str in display_mapping.items():
        if skill_str:
            pdf.set_font(FONT_FAM, 'B', BASE_SIZE)
            pdf.cell(65, 5, f"{category}: ", ln=False)
            pdf.set_font(FONT_FAM, '', BASE_SIZE)
            # Remove any stray newlines from AI output
            clean_str = skill_str.replace('\n', ' ').strip()
            pdf.multi_cell(0, 5, clean_str)

    # Professional Experience
    pdf.ln(4)
    pdf.set_font(FONT_FAM, 'B', BASE_SIZE)
    pdf.cell(0, 6, "PROFESSIONAL EXPERIENCE", ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())

    for exp in data.get("Experience", []):
        pdf.ln(2)
        pdf.set_font(FONT_FAM, 'B', BASE_SIZE)
        header_str = f"{exp.get('Role', '')} - {exp.get('Company', '')}, {exp.get('Location', '')} ({exp.get('Dates', '')})"
        pdf.cell(0, 6, header_str, ln=True)

        for project in exp.get("Projects", []):
            pdf.set_font(FONT_FAM, 'B', BASE_SIZE)
            pdf.cell(0, 6, f"Project: {project.get('Name', '')}", ln=True)

            pdf.set_font(FONT_FAM, '', BASE_SIZE)
            for bullet in project.get("Bullets", []):
                # Ensure no markdown artifacts slip through to break the font
                clean_bullet = bullet.replace('*', '').replace('$', '')
                pdf.multi_cell(0, 5, f"- {clean_bullet}")

            if project.get("Environment"):
                pdf.set_font(FONT_FAM, '', BASE_SIZE)
                clean_env = project.get("Environment", "").replace(
                    '*', '').replace('$', '')
                pdf.multi_cell(0, 5, f"Environment: {clean_env}")
            pdf.ln(1)

    # Education
    pdf.ln(2)
    pdf.set_font(FONT_FAM, 'B', BASE_SIZE)
    pdf.cell(0, 6, "EDUCATION", ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())

    for edu in data.get("Education", []):
        pdf.ln(2)
        pdf.set_font(FONT_FAM, 'B', BASE_SIZE)
        pdf.cell(
            0, 6, f"{edu.get('School', '')}, {edu.get('Location', '')}", ln=True)
        pdf.set_font(FONT_FAM, '', BASE_SIZE)
        pdf.cell(
            0, 5, f"{edu.get('Degree', '')} | {edu.get('Dates', '')}", ln=True)
        if edu.get("Coursework"):
            pdf.cell(
                0, 5, f"Relevant Courses: {edu.get('Coursework', '')}", ln=True)

    return pdf.output(dest='S').encode('latin-1')

# --- MODULAR FUNCTIONS ---


def template_editor():
    st.subheader("📄 Template-Preserving AI Editor")
    jd = st.text_area("Paste Job Description here:", height=200)
    company = st.text_input("Company Name:")
    if st.button("Generate & Download Tailored Resume"):
        if jd and company:
            with st.spinner(f"AI is analyzing your 6+ years of experience to match {company}..."):
                tailored_data = ai_tailor_logic(RESUME_DATA, jd)
                pdf_bytes = generate_resume_pdf(tailored_data, company)

                st.success(f"Resume tailored for {company}!")
                st.download_button(
                    label="Download Tailored PDF",
                    data=pdf_bytes,
                    file_name=f"Sai_Gogineni_Resume_{company}.pdf",
                    mime="application/pdf"
                )
        else:
            st.warning("Please fill in both fields before optimizing.")


def cover_letter_tool():
    st.subheader("✉️ Cover Letter Generator")
    st.text_area("Paste Job Description for Cover Letter:")
    if st.button("Draft Cover Letter"):
        st.success("Cover Letter drafted based on your Master's and Experience!")


def email_gen_tool():
    st.subheader("📧 Professional Email Generator")
    option = st.selectbox(
        "Type of Email", ["Recruiter Outreach", "Follow-up", "Networking"])
    if st.button("Generate Email Text"):
        st.write("Subject: Data Science Role - Sai Gopi Nani")


# --- MAIN APP UI ---
st.set_page_config(page_title="AI Career Command Center", layout="wide")
st.title("🚀 AI Career Command Center")
st.write("Select a tool below to accelerate your job application process.")

col1, col2, col3, col4 = st.columns(4)

if "active_tool" not in st.session_state:
    st.session_state.active_tool = "None"

with col1:
    if st.button("Resume Editor", use_container_width=True):
        st.session_state.active_tool = "Resume"
with col2:
    if st.button("Cover Letter", use_container_width=True):
        st.session_state.active_tool = "CoverLetter"
with col3:
    if st.button("Email Gen", use_container_width=True):
        st.session_state.active_tool = "Email"
with col4:
    if st.button("Future Tool", use_container_width=True):
        st.session_state.active_tool = "Future"

st.divider()

if st.session_state.active_tool == "Resume":
    template_editor()
elif st.session_state.active_tool == "CoverLetter":
    cover_letter_tool()
elif st.session_state.active_tool == "Email":
    email_gen_tool()
elif st.session_state.active_tool == "Future":
    st.write("🏗️ This slot is reserved for your next big idea!")
else:
    st.info("Click a button above to get started.")
