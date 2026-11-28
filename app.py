import os
import re

import pdfplumber
import streamlit as st
from groq import Groq
from serpapi import GoogleSearch


st.set_page_config(
    page_title="CareerPilot | Your career, in motion",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
    :root{--ink:#17211d;--muted:#78827d;--green:#176b52;--green-dark:#10513f;--mint:#e8f4ee;--paper:#f7f8f5;--line:#e5e9e4}
    html,body,[class*="css"]{font-family:'DM Sans',sans-serif}.stApp{background:var(--paper);color:var(--ink)}
    [data-testid="stHeader"]{background:rgba(247,248,245,.92)}[data-testid="stSidebar"]{background:#fff;border-right:1px solid var(--line)}
    [data-testid="stSidebar"]>div{padding-top:1.5rem}.block-container{max-width:1280px;padding:2rem 2.4rem 4rem}
    h1,h2,h3{font-family:'Manrope',sans-serif!important;color:var(--ink);letter-spacing:-.035em}h1{font-weight:800!important}h2,h3{font-weight:700!important}
    p,label{color:#3e4b45}[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);padding:1.1rem 1.2rem;border-radius:16px;box-shadow:0 4px 16px rgba(28,48,38,.035)}
    [data-testid="stMetricLabel"]{color:var(--muted);font-weight:600}[data-testid="stMetricValue"]{color:var(--green-dark);font-family:'Manrope',sans-serif;font-weight:800}
    .stButton>button,.stDownloadButton>button{border-radius:10px;min-height:2.8rem;font-weight:700;border:1px solid var(--green);transition:.2s ease}
    .stButton>button[kind="primary"]{background:var(--green);color:#fff}.stButton>button[kind="primary"]:hover{background:var(--green-dark);border-color:var(--green-dark);transform:translateY(-1px)}
    .stTextInput input,[data-testid="stFileUploader"] section{border-radius:10px}[data-testid="stFileUploader"] section{border:1px dashed #b6c8bd;background:#fbfdfb}
    [data-testid="stTabs"] [data-baseweb="tab-list"]{gap:8px;border-bottom:1px solid var(--line)}[data-testid="stTabs"] button[role="tab"]{padding:.8rem 1rem;color:var(--muted);font-weight:700}
    [data-testid="stTabs"] button[role="tab"][aria-selected="true"]{color:var(--green);border-bottom-color:var(--green)}
    .brand-mark{display:flex;align-items:center;gap:10px;margin:0 0 1.6rem}.brand-icon{display:grid;place-items:center;width:40px;height:40px;border-radius:13px;color:white;background:linear-gradient(135deg,#237c5f,#10513f);font-size:21px;box-shadow:0 7px 18px #176b5230}
    .brand-name{font:800 17px 'Manrope',sans-serif;color:var(--ink);line-height:1.1}.brand-caption{font-size:11px;color:var(--muted);margin-top:3px}
    .hero{position:relative;overflow:hidden;padding:2.1rem 2.2rem;border-radius:22px;background:linear-gradient(115deg,#113e32 0%,#176b52 65%,#39856a 100%);color:#fff;margin-bottom:1.6rem}
    .hero:after{content:'✦';position:absolute;right:5%;top:-50px;font-size:230px;line-height:1;color:rgba(255,255,255,.07);transform:rotate(12deg)}
    .hero-kicker{color:#b7decb;text-transform:uppercase;letter-spacing:.14em;font-weight:700;font-size:11px;margin-bottom:10px}
    .hero-title{font:800 clamp(27px,4vw,42px)/1.1 'Manrope',sans-serif;color:white;letter-spacing:-.045em;max-width:680px}
    .hero-copy{color:#d7e9df;font-size:15px;max-width:600px;margin-top:12px}.section-eyebrow{color:var(--green);text-transform:uppercase;letter-spacing:.12em;font-size:11px;font-weight:800;margin:.4rem 0 .45rem}
    .section-title{font:800 23px 'Manrope',sans-serif;letter-spacing:-.035em;color:var(--ink);margin:0 0 .25rem}.section-copy{color:var(--muted);font-size:14px;margin:0 0 1.1rem}
    .soft-card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:1.15rem 1.25rem;margin-bottom:.85rem;box-shadow:0 4px 16px rgba(28,48,38,.025)}
    .job-title{font:700 17px 'Manrope',sans-serif;color:var(--ink);margin-bottom:4px}.job-meta{color:var(--muted);font-size:13px}
    .tag{display:inline-block;padding:5px 10px;border-radius:999px;background:var(--mint);color:var(--green-dark);font-size:12px;font-weight:700;margin:3px 4px 3px 0}
    .side-note{padding:12px 13px;background:#f2f7f3;border:1px solid #e4eee7;border-radius:12px;color:#52635a;font-size:12px;line-height:1.55}
    .login-card{background:#fff;border:1px solid var(--line);border-radius:22px;padding:2rem;box-shadow:0 18px 55px rgba(28,48,38,.08)}
    .login-kicker{color:var(--green);text-transform:uppercase;letter-spacing:.14em;font-weight:800;font-size:11px;margin-bottom:10px}
    .login-title{font:800 clamp(28px,4vw,40px)/1.12 'Manrope',sans-serif;color:var(--ink);letter-spacing:-.045em}
    .login-copy{color:var(--muted);font-size:15px;margin:12px 0 22px}.login-benefit{color:#52635a;font-size:14px;padding:8px 0}
    .footer-note{text-align:center;color:#98a19b;font-size:12px;padding-top:2rem}
    @media(max-width:760px){.block-container{padding:1.1rem 1rem 3rem}.hero{padding:1.5rem;border-radius:17px}.hero:after{right:-25px;font-size:150px}[data-testid="stMetric"]{padding:.8rem}.login-card{padding:1.4rem}}
    </style>
    """,
    unsafe_allow_html=True,
)


def get_secret(name: str) -> str:
    """Read an API key from environment variables or Streamlit secrets."""
    value = os.getenv(name, "").strip()
    if value:
        return value
    try:
        return str(st.secrets.get(name, "")).strip()
    except Exception:
        return ""


def extract_resume_text(upload) -> str:
    chunks = []
    with pdfplumber.open(upload) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                chunks.append(page_text)
    return "\n\n".join(chunks).strip()


def render_brand() -> None:
    st.markdown(
        '<div class="brand-mark"><div class="brand-icon">✦</div><div><div class="brand-name">CareerPilot</div><div class="brand-caption">Your next move starts here</div></div></div>',
        unsafe_allow_html=True,
    )


# OIDC authentication is handled by Streamlit; no passwords are stored by this app.
try:
    logged_in = bool(st.user.is_logged_in)
except Exception:
    logged_in = False

if not logged_in:
    left, right = st.columns([1.05, 0.95], gap="large", vertical_alignment="center")
    with left:
        st.markdown(
            '<div class="hero"><div class="hero-kicker">A clearer path to your next role</div><div class="hero-title">Make your experience<br>work harder for you.</div><div class="hero-copy">Understand your strengths, sharpen your resume, and discover opportunities — all in one calm, focused workspace.</div></div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="login-benefit">✦ &nbsp; Get a practical snapshot of your resume strengths</div>', unsafe_allow_html=True)
        st.markdown('<div class="login-benefit">✦ &nbsp; Explore roles and opportunities matched to you</div>', unsafe_allow_html=True)
        st.markdown('<div class="login-benefit">✦ &nbsp; Keep your career tools together in one place</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="login-card"><div class="login-kicker">Welcome to CareerPilot</div><div class="login-title">Your next chapter<br>starts here.</div><div class="login-copy">Sign in securely to access your resume studio and personalized job search.</div></div>', unsafe_allow_html=True)
        try:
            auth_configured = "auth" in st.secrets
        except Exception:
            auth_configured = False
        if auth_configured:
            if st.button("Continue securely", type="primary", use_container_width=True):
                st.login()
        else:
            st.info("Login is not configured yet. An administrator must add an OIDC provider in Streamlit secrets before sign-in can be enabled.")
            with st.expander("Setup guidance"):
                st.markdown("Configure Streamlit's built-in OpenID Connect authentication in `.streamlit/secrets.toml` using your identity provider. Add `redirect_uri`, a strong `cookie_secret`, `client_id`, `client_secret`, and `server_metadata_url` under `[auth]`. Register the matching redirect URL with your provider. Keep secrets out of Git.")
    st.markdown('<div class="footer-note">Secure sign-in powered by your configured identity provider · ✦</div>', unsafe_allow_html=True)
    st.stop()

SKILLS = [
    "python", "java", "sql", "machine learning", "data analytics", "power bi",
    "excel", "pandas", "numpy", "scikit-learn", "mysql", "flask", "opencv",
    "communication", "teamwork", "aws", "azure", "docker", "git", "javascript",
    "react", "statistics", "tableau",
]
REQUIRED_SKILLS = ["python", "sql", "machine learning", "power bi", "communication", "teamwork"]
ROLE_MAP = {
    "python": ["Python Developer", "Backend Developer"],
    "sql": ["Data Analyst", "Database Developer"],
    "machine learning": ["Machine Learning Engineer", "AI Engineer"],
    "power bi": ["Business Intelligence Analyst", "BI Developer"],
    "react": ["Frontend Developer"], "java": ["Java Developer"],
    "tableau": ["Data Visualization Analyst"],
}
SALARY_MAP = {
    "machine learning": ("Machine Learning Engineer", "₹6–12 LPA"),
    "python": ("Python Developer", "₹4–8 LPA"),
    "sql": ("Data Analyst", "₹4–10 LPA"),
    "power bi": ("BI Analyst", "₹4–9 LPA"),
}

with st.sidebar:
    render_brand()
    st.markdown("### Your workspace")
    st.caption("A focused toolkit for your next career move.")
    st.markdown("---")
    st.markdown("**Quick start**")
    st.markdown("1. Upload a text-based PDF resume\n2. Review your skills and fit\n3. Find roles that match")
    st.markdown("---")
    st.markdown("**Privacy first**")
    st.markdown('<div class="side-note">Your resume is processed for this session and is not saved by this app. AI and job-search features require API keys configured as environment variables or Streamlit secrets.</div>', unsafe_allow_html=True)
    st.markdown("\n")
    if st.button("Sign out", use_container_width=True):
        st.logout()
    st.caption("CAREERPILOT · CAREER TOOLS")

st.markdown(
    '<div class="hero"><div class="hero-kicker">A clearer path to your next role</div><div class="hero-title">Make your experience<br>work harder for you.</div><div class="hero-copy">Understand your strengths, sharpen your resume, and discover opportunities — all in one calm, focused workspace.</div></div>',
    unsafe_allow_html=True,
)

for key, default in (("resume_text", ""), ("resume_name", ""), ("job_results", []), ("ai_result", "")):
    if key not in st.session_state:
        st.session_state[key] = default

uploaded_file = st.file_uploader(
    "Start with your resume", type=["pdf"],
    help="Upload a text-based PDF. Scanned image-only PDFs may not contain extractable text.",
)
if uploaded_file and uploaded_file.name != st.session_state.resume_name:
    try:
        st.session_state.resume_text = extract_resume_text(uploaded_file)
        st.session_state.resume_name = uploaded_file.name
        st.session_state.ai_result = ""
    except Exception as exc:
        st.error(f"We couldn't read that PDF. Please try another file. Details: {exc}")

resume_text = st.session_state.resume_text
found_skills = [skill for skill in SKILLS if re.search(r"(?<!\w)" + re.escape(skill) + r"(?!\w)", resume_text.lower())]
score = min(100, round(len(found_skills) / 12 * 100)) if resume_text else 0
missing_skills = [skill for skill in REQUIRED_SKILLS if skill not in found_skills]
if resume_text:
    st.success(f"Resume ready · {st.session_state.resume_name}")
elif uploaded_file:
    st.warning("No selectable text was found. This may be a scanned PDF; try an OCR-enabled or text-based version.")

metric_cols = st.columns(4)
with metric_cols[0]:
    st.metric("Resume status", "Ready" if resume_text else "Not uploaded", help="Upload a PDF to unlock your personalized insights.")
with metric_cols[1]:
    st.metric("Skills found", len(found_skills) if resume_text else "—")
with metric_cols[2]:
    st.metric("Resume signal", f"{score}/100" if resume_text else "—", help="A simple keyword coverage indicator, not a formal ATS score.")
with metric_cols[3]:
    st.metric("Suggested roles", len({role for skill in found_skills for role in ROLE_MAP.get(skill, [])}) if resume_text else "—")

resume_tab, jobs_tab, guide_tab = st.tabs(["✦  Resume studio", "⌕  Job search", "↗  Career toolkit"])

with resume_tab:
    st.markdown('<div class="section-eyebrow">Your profile</div><div class="section-title">Resume studio</div><div class="section-copy">Turn your resume into a practical snapshot of your strengths and next steps.</div>', unsafe_allow_html=True)
    if not resume_text:
        st.info("Upload a PDF above to see your skills profile, role suggestions, and resume insights.")
    else:
        left, right = st.columns([1.05, 1.4], gap="large")
        with left:
            st.markdown("#### Skills detected")
            if found_skills:
                st.markdown(" ".join(f'<span class="tag">{skill.title()}</span>' for skill in found_skills), unsafe_allow_html=True)
            else:
                st.caption("No skills from the current matching list were detected. Review the extracted text below.")
            st.markdown("#### Skill gaps to explore")
            if missing_skills:
                st.write("These common skills were not detected in the uploaded text:")
                st.markdown(" ".join(f'<span class="tag">{skill.title()}</span>' for skill in missing_skills), unsafe_allow_html=True)
            else:
                st.success("All baseline skills in this checklist were detected.")
            with st.expander("Preview extracted resume text"):
                st.text_area("Extracted text", resume_text, height=260, label_visibility="collapsed")
        with right:
            st.markdown("#### Roles that align with your skills")
            suggested_roles = list(dict.fromkeys(role for skill in found_skills for role in ROLE_MAP.get(skill, [])))
            if suggested_roles:
                for role in suggested_roles[:6]:
                    st.markdown(f'<div class="soft-card"><div class="job-title">{role}</div><div class="job-meta">Suggested from the skills identified in your resume</div></div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="soft-card"><div class="job-title">Your next role is still taking shape</div><div class="job-meta">Add more detail about your tools, projects, and experience to improve role suggestions.</div></div>', unsafe_allow_html=True)
        st.markdown("#### AI resume review")
        groq_key = get_secret("GROQ_API_KEY")
        if not groq_key:
            st.info("To enable AI feedback, add `GROQ_API_KEY` to your environment or Streamlit secrets. Your resume insights above work without it.")
        elif st.button("Generate my AI review", type="primary", key="analyze_resume"):
            try:
                client = Groq(api_key=groq_key)
                prompt = f"Review this resume constructively and concisely. Clearly separate observed facts from suggestions. Include strengths, improvement opportunities, missing skills for common roles, suggested job titles, and 5 actionable resume edits. Do not invent experience or claim a formal ATS score.\n\nResume text:\n{resume_text[:18000]}"
                with st.spinner("Reviewing your resume…"):
                    response = client.chat.completions.create(model="llama-3.3-70b-versatile", messages=[{"role": "user", "content": prompt}])
                st.session_state.ai_result = response.choices[0].message.content or "No review was returned."
            except Exception as exc:
                st.error(f"AI review failed. Check your Groq API key and connection. Details: {exc}")
        if st.session_state.ai_result:
            st.markdown(st.session_state.ai_result)

with jobs_tab:
    st.markdown('<div class="section-eyebrow">Find your next move</div><div class="section-title">Job search</div><div class="section-copy">Search current listings by role and location. Results are provided by Google Jobs via SerpApi.</div>', unsafe_allow_html=True)
    with st.form("job_search_form"):
        role_col, location_col = st.columns([1.2, 1])
        with role_col:
            job_role = st.text_input("Job title or keywords", value="Python Developer", placeholder="e.g. Data Analyst")
        with location_col:
            job_location = st.text_input("Location", value="Bangalore", placeholder="e.g. Remote, India")
        search_submitted = st.form_submit_button("Search opportunities", type="primary", use_container_width=True)
    if search_submitted:
        serp_key = get_secret("SERPAPI_API_KEY")
        if not job_role.strip() or not job_location.strip():
            st.warning("Enter both a role and location to search.")
        elif not serp_key:
            st.info("To enable live job listings, add `SERPAPI_API_KEY` to your environment or Streamlit secrets.")
        else:
            try:
                params = {"engine": "google_jobs", "q": f"{job_role.strip()} jobs in {job_location.strip()}", "hl": "en", "api_key": serp_key}
                with st.spinner("Finding relevant opportunities…"):
                    results = GoogleSearch(params).get_dict()
                st.session_state.job_results = results.get("jobs_results", [])[:10]
                if results.get("error"):
                    st.error(f"Job search provider returned an error: {results['error']}")
            except Exception as exc:
                st.error(f"Job search failed. Check your SerpApi key and connection. Details: {exc}")
    if st.session_state.job_results:
        st.markdown(f"#### {len(st.session_state.job_results)} opportunities to explore")
        for job in st.session_state.job_results:
            extensions = job.get("detected_extensions") or {}
            st.markdown(f'<div class="soft-card"><div class="job-title">{job.get("title", "Role not specified")}</div><div class="job-meta">{job.get("company_name", "Company not specified")} · {job.get("location", "Location not specified")}</div></div>', unsafe_allow_html=True)
            details = [extensions.get("posted_at"), extensions.get("schedule_type"), extensions.get("salary")]
            details = [str(detail) for detail in details if detail]
            if details:
                st.caption(" · ".join(details))
            description = job.get("description", "")
            if description:
                with st.expander("View job summary"):
                    st.write(description[:1800] + ("…" if len(description) > 1800 else ""))
            apply_options = job.get("apply_options") or []
            link = (apply_options[0].get("link") if apply_options else None) or job.get("share_link")
            if link:
                st.link_button("View opportunity", link)
    elif search_submitted:
        st.warning("No matching listings were returned. Try a broader title or nearby location.")
    else:
        st.markdown('<div class="soft-card"><div class="job-title">A better search starts with a clear target</div><div class="job-meta">Choose a role and location above. Your search results will appear here, ready to compare.</div></div>', unsafe_allow_html=True)

with guide_tab:
    st.markdown('<div class="section-eyebrow">Small steps, real momentum</div><div class="section-title">Career toolkit</div><div class="section-copy">Practical ideas to help your experience stand out.</div>', unsafe_allow_html=True)
    tip_col, salary_col = st.columns([1.1, 1], gap="large")
    with tip_col:
        st.markdown("#### Resume checklist")
        for tip in ["Lead with a concise summary tailored to the role.", "Show outcomes with numbers, scope, or time saved.", "Use clear section headings and consistent formatting.", "Mirror relevant language from each job description truthfully.", "Add project links, certifications, and a current contact profile."]:
            st.markdown(f'<div class="soft-card">✓ &nbsp; {tip}</div>', unsafe_allow_html=True)
    with salary_col:
        st.markdown("#### Indicative role ranges")
        st.caption("Broad India-market estimates only; actual compensation varies by experience, city, and company.")
        if resume_text:
            displayed = False
            for skill, (role, salary) in SALARY_MAP.items():
                if skill in found_skills:
                    st.markdown(f'<div class="soft-card"><div class="job-title">{role}</div><div class="job-meta">Indicative range · {salary}</div></div>', unsafe_allow_html=True)
                    displayed = True
            if not displayed:
                st.info("Upload a resume with relevant skills to see indicative role examples.")
        else:
            st.info("Upload a resume to personalize the role examples.")
    st.markdown("#### How the resume signal works")
    st.caption("The Resume signal is a simple count of recognized keywords in the resume text. It is not a hiring decision or a formal ATS score, and should be treated as a starting point for review.")

st.markdown('<div class="footer-note">Built to make your next career move feel a little clearer. &nbsp;✦</div>', unsafe_allow_html=True)
