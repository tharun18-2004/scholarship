from datetime import date

import pandas as pd
import streamlit as st

from config import (
    ADMIN_PASSWORD,
    ADMIN_USERNAME,
    APPLICATION_FILE,
    DATA_FILE,
    PORTAL_SCHOLARSHIPS,
    SSP_PORTAL_URL,
    SSP_REQUIRED_FIELDS,
)
from matcher import (
    ai_ranked_matches,
    build_effective_country_text,
    build_effective_field_text,
    build_effective_study_level_text,
    normalize_applicant_type_text,
    normalize_country_text,
    normalize_field_text,
    normalize_study_level_text,
    student_chat_response,
)
from storage import (
    build_application_record,
    determine_eligibility,
    estimate_scholarship_amount,
    load_applications,
    load_submissions,
    save_application,
    update_application_status,
    update_payment_status,
)


st.set_page_config(page_title="National Scholarship Portal", page_icon=":government_building:", layout="wide")


def inject_portal_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }
        #MainMenu, footer, header { visibility: hidden; }
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(22, 163, 74, 0.10), transparent 26%),
                linear-gradient(180deg, #08111b 0%, #0c1622 100%);
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0d1b2a 0%, #08111b 100%) !important;
            border-right: 1px solid #1f3446 !important;
        }
        [data-testid="stSidebar"] * {
            color: #dce9f5 !important;
        }
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background: rgba(12, 22, 34, 0.88);
            border: 1px solid #1f3446;
            border-radius: 18px;
            padding: 8px;
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.20);
        }
        .stTabs [data-baseweb="tab"] {
            background: transparent !important;
            border-radius: 12px !important;
            color: #a9bdd1 !important;
            padding: 10px 18px !important;
            font-weight: 700 !important;
        }
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #166534, #16a34a) !important;
            color: #f8fff9 !important;
        }
        .stButton > button, .stDownloadButton > button {
            border-radius: 12px !important;
            border: 1px solid #27503a !important;
            background: linear-gradient(135deg, #166534, #15803d) !important;
            color: white !important;
            font-weight: 700 !important;
            box-shadow: 0 10px 25px rgba(20, 83, 45, 0.25) !important;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
            opacity: 0.95 !important;
            transform: translateY(-1px) !important;
        }
        .stTextInput input, .stNumberInput input, .stTextArea textarea,
        .stSelectbox [data-baseweb="select"] > div, .stDateInput input {
            background: #0f1b28 !important;
            border: 1px solid #203447 !important;
            color: #e6eff8 !important;
            border-radius: 12px !important;
        }
        [data-testid="stMetric"], [data-testid="stDataFrame"], .streamlit-expanderHeader, .streamlit-expanderContent {
            background: #0f1b28 !important;
            border: 1px solid #203447 !important;
            color: #e6eff8 !important;
            border-radius: 16px !important;
        }
        [data-testid="stMetricLabel"] {
            color: #91a9bf !important;
            font-size: 0.74rem !important;
            text-transform: uppercase !important;
            letter-spacing: 0.05em !important;
        }
        [data-testid="stMetricValue"] {
            color: #f6fbff !important;
            font-size: 1.35rem !important;
            line-height: 1.2 !important;
        }
        h1, h2, h3, p, label, .stMarkdown, .stCaption {
            color: #e6eff8 !important;
        }
        .portal-hero {
            background: linear-gradient(135deg, rgba(15, 37, 64, 0.96), rgba(8, 17, 27, 0.98));
            border: 1px solid #203447;
            border-radius: 24px;
            padding: 24px 28px;
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.24);
            margin-bottom: 18px;
        }
        .portal-kicker {
            color: #7dd3a6;
            font-size: 0.78rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.10em;
            margin-bottom: 8px;
        }
        .portal-title {
            color: #f4fbff;
            font-size: 2rem;
            font-weight: 800;
            margin: 0;
        }
        .portal-subtitle {
            color: #9ab2c8;
            margin-top: 8px;
            font-size: 0.95rem;
        }
        .gov-card {
            background: linear-gradient(180deg, #0f1b28 0%, #0c1622 100%);
            border: 1px solid #203447;
            border-radius: 20px;
            padding: 18px;
            box-shadow: 0 14px 34px rgba(0, 0, 0, 0.18);
            margin-bottom: 14px;
        }
        .gov-card-title {
            color: #f6fbff;
            font-size: 1.08rem;
            font-weight: 700;
            margin-bottom: 6px;
        }
        .gov-card-meta {
            color: #97afc5;
            font-size: 0.88rem;
            margin-bottom: 12px;
        }
        .gov-card-body {
            color: #d5e3ef;
            font-size: 0.92rem;
            line-height: 1.6;
        }
        .gov-chip-row {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin: 12px 0 14px 0;
        }
        .gov-chip {
            display: inline-block;
            background: rgba(22, 163, 74, 0.12);
            color: #94f0b0;
            border: 1px solid rgba(22, 163, 74, 0.24);
            border-radius: 999px;
            padding: 5px 10px;
            font-size: 0.78rem;
            font-weight: 700;
        }
        .gov-chip-neutral {
            background: rgba(59, 130, 246, 0.10);
            color: #9dc7ff;
            border: 1px solid rgba(59, 130, 246, 0.20);
        }
        .status-badge {
            display: inline-block;
            padding: 6px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 800;
        }
        .status-pending { background: rgba(245, 158, 11, 0.14); color: #facc15; border: 1px solid rgba(245, 158, 11, 0.28); }
        .status-review { background: rgba(59, 130, 246, 0.14); color: #93c5fd; border: 1px solid rgba(59, 130, 246, 0.24); }
        .status-approved { background: rgba(22, 163, 74, 0.14); color: #86efac; border: 1px solid rgba(22, 163, 74, 0.24); }
        .status-rejected { background: rgba(239, 68, 68, 0.14); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.24); }
        .section-card {
            background: #0f1b28;
            border: 1px solid #203447;
            border-radius: 18px;
            padding: 18px;
            margin-bottom: 14px;
        }
        .chat-shell {
            display: grid;
            grid-template-columns: minmax(280px, 0.95fr) minmax(0, 2.05fr);
            gap: 18px;
            align-items: start;
        }
        .chat-sidebar-panel {
            position: sticky;
            top: 12px;
            background: linear-gradient(180deg, #0f1b28 0%, #0b1520 100%);
            border: 1px solid #203447;
            border-radius: 20px;
            padding: 18px;
            box-shadow: 0 14px 34px rgba(0, 0, 0, 0.18);
        }
        .chat-main-panel {
            background: linear-gradient(180deg, #0f1b28 0%, #0b1520 100%);
            border: 1px solid #203447;
            border-radius: 22px;
            padding: 18px;
            box-shadow: 0 14px 34px rgba(0, 0, 0, 0.18);
        }
        .chat-panel-title {
            color: #f4fbff;
            font-size: 1.05rem;
            font-weight: 800;
            margin-bottom: 4px;
        }
        .chat-panel-subtitle {
            color: #93a9bc;
            font-size: 0.9rem;
            margin-bottom: 14px;
        }
        .chat-profile-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 10px;
            margin-bottom: 12px;
        }
        .chat-profile-card {
            background: #101c29;
            border: 1px solid #203447;
            border-radius: 16px;
            padding: 12px;
        }
        .chat-profile-label {
            color: #8fa7bc;
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 4px;
            font-weight: 700;
        }
        .chat-profile-value {
            color: #f8fdff;
            font-size: 0.95rem;
            font-weight: 700;
        }
        .chat-chip-row {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin: 8px 0 14px 0;
        }
        .chat-chip {
            display: inline-block;
            background: rgba(22, 163, 74, 0.14);
            color: #9eedb8;
            border: 1px solid rgba(22, 163, 74, 0.28);
            border-radius: 999px;
            padding: 6px 10px;
            font-size: 0.76rem;
            font-weight: 700;
        }
        .chat-message-shell {
            background: #0d1824;
            border: 1px solid #1f3446;
            border-radius: 18px;
            padding: 12px;
            margin-bottom: 14px;
            min-height: 360px;
        }
        [data-testid="stChatMessage"] {
            border-radius: 18px !important;
            padding: 0.55rem 0.5rem !important;
            margin-bottom: 8px !important;
        }
        [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
            background: linear-gradient(135deg, #142235, #17283d) !important;
            border: 1px solid #294663 !important;
        }
        [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
            background: linear-gradient(135deg, #101a27, #0f1722) !important;
            border: 1px solid #1f3446 !important;
        }
        [data-testid="stChatInput"] {
            position: sticky;
            bottom: 0;
            background: rgba(8, 17, 27, 0.92);
            border-top: 1px solid #1f3446;
            padding-top: 10px;
            backdrop-filter: blur(10px);
        }
        [data-testid="stChatInput"] > div {
            border-radius: 16px !important;
            border: 1px solid #264159 !important;
            background: #101c29 !important;
            box-shadow: 0 10px 24px rgba(0,0,0,0.20) !important;
        }
        @media (max-width: 980px) {
            .chat-shell {
                grid-template-columns: 1fr;
            }
            .chat-sidebar-panel {
                position: static;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_state() -> None:
    if "admin_logged_in" not in st.session_state:
        st.session_state.admin_logged_in = False
    if "selected_scholarship_id" not in st.session_state:
        st.session_state.selected_scholarship_id = PORTAL_SCHOLARSHIPS[0]["scholarship_id"]
    if "smart_match_results" not in st.session_state:
        st.session_state.smart_match_results = []
    if "smart_match_status" not in st.session_state:
        st.session_state.smart_match_status = ""
    if "smart_review_message" not in st.session_state:
        st.session_state.smart_review_message = ""
    if "smart_document_message" not in st.session_state:
        st.session_state.smart_document_message = ""
    if "pre_submission_summary" not in st.session_state:
        st.session_state.pre_submission_summary = {}
    if "student_chat_messages" not in st.session_state:
        st.session_state.student_chat_messages = []
    if "student_chat_profile" not in st.session_state:
        st.session_state.student_chat_profile = {
            "name": "",
            "marks": 80.0,
            "income": 300000.0,
            "course": "",
            "level": "Undergraduate",
        }


def status_badge(status: str) -> str:
    mapping = {
        "Pending": "status-pending",
        "Under Review": "status-review",
        "Approved": "status-approved",
        "Rejected": "status-rejected",
    }
    css_class = mapping.get(status, "status-pending")
    return f'<span class="status-badge {css_class}">{status}</span>'


def build_verification_timeline(status: str) -> list[dict]:
    steps = [
        {"label": "Application Submitted", "state": "done"},
        {"label": "Under Review", "state": "pending"},
        {"label": "Approved / Rejected", "state": "pending"},
        {"label": "Payment Initiated", "state": "pending"},
    ]
    if status == "Pending":
        return steps
    if status == "Under Review":
        steps[1]["state"] = "done"
        return steps
    if status == "Approved":
        steps[1]["state"] = "done"
        steps[2] = {"label": "Approved", "state": "done"}
        steps[3]["state"] = "done"
        return steps
    if status == "Rejected":
        steps[1]["state"] = "done"
        steps[2] = {"label": "Rejected", "state": "done"}
        steps[3] = {"label": "Payment Initiated", "state": "blocked"}
        return steps
    return steps


def render_timeline(status: str) -> None:
    steps = build_verification_timeline(status)
    timeline_html = []
    color_map = {
        "done": ("#86efac", "rgba(22, 163, 74, 0.18)", "rgba(22, 163, 74, 0.3)"),
        "pending": ("#93c5fd", "rgba(59, 130, 246, 0.14)", "rgba(59, 130, 246, 0.24)"),
        "blocked": ("#fca5a5", "rgba(239, 68, 68, 0.14)", "rgba(239, 68, 68, 0.24)"),
    }
    for index, step in enumerate(steps, start=1):
        text_color, bg_color, border_color = color_map.get(step["state"], color_map["pending"])
        timeline_html.append(
            f"""
            <div style="display:flex;align-items:center;gap:12px;margin-bottom:10px;">
                <div style="width:34px;height:34px;border-radius:999px;background:{bg_color};border:1px solid {border_color};display:flex;align-items:center;justify-content:center;color:{text_color};font-weight:800;">
                    {index}
                </div>
                <div style="color:#e6eff8;font-weight:600;">{step['label']}</div>
            </div>
            """
        )
    st.markdown(
        f"""
        <div class="section-card">
            <div class="gov-card-title">Verification Timeline</div>
            {''.join(timeline_html)}
        </div>
        """,
        unsafe_allow_html=True,
    )


def generate_portal_message(application: dict, message_type: str) -> str:
    name = application.get("name", "Applicant")
    scholarship = application.get("scholarship", "Scholarship")
    status = application.get("status", "Pending")
    payment_status = application.get("payment_status", "Not Initiated")
    payment_reference = application.get("payment_reference", "") or "Awaiting Reference"
    review_note = application.get("review_note", "No additional note available.")
    documents_uploaded = application.get("documents_uploaded", "0")
    amount = f"Rs. {int(float(application.get('amount', 0) or 0)):,}"
    if message_type == "Status Explanation":
        return (
            f"Dear {name}, your application for {scholarship} is currently marked as {status}. "
            f"Portal note: {review_note}. Please continue monitoring the portal for updates."
        )
    if message_type == "Document Reminder":
        return (
            f"Dear {name}, your application for {scholarship} has {documents_uploaded} supporting document(s) recorded in the portal. "
            f"Please verify Aadhaar, income certificate, and all mandatory supporting documents before final review. "
            f"Portal note: {review_note}."
        )
    if message_type == "Approval Notice":
        return (
            f"Dear {name}, your application for {scholarship} has been approved. "
            f"The sanctioned amount is {amount}. Payment status is currently {payment_status}. "
            f"Reference: {payment_reference}."
        )
    if message_type == "Payment Notice":
        return (
            f"Dear {name}, the payment update for {scholarship} is {payment_status}. "
            f"Payment reference: {payment_reference}. Sanctioned amount: {amount}. "
            "Please retain this reference for future communication."
        )
    return f"Dear {name}, your application for {scholarship} is being processed. Current status: {status}."


def build_ssp_readiness(
    name: str,
    aadhaar: str,
    course: str,
    bank_name: str,
    bank_account: str,
    ifsc_code: str,
    mobile_number: str,
    email_id: str,
    sslc_number: str,
    rd_number: str,
    district_address: str,
    college_registration_number: str,
    aadhaar_file,
    income_file,
    other_docs,
) -> tuple[int, list[str]]:
    missing = []
    if not name.strip():
        missing.append("Applicant Name")
    if len(aadhaar.strip()) != 12 or not aadhaar.strip().isdigit():
        missing.append("Valid Aadhaar Number")
    if not mobile_number.strip():
        missing.append("Mobile Number")
    if not email_id.strip():
        missing.append("Email ID")
    if not sslc_number.strip():
        missing.append("SSLC Registration Number")
    if not rd_number.strip():
        missing.append("Caste And Income Certificate RD Number")
    if not district_address.strip():
        missing.append("District / Taluk / Address")
    if not college_registration_number.strip():
        missing.append("College Registration Number")
    if not course.strip():
        missing.append("Course / College Details")
    if not bank_name.strip() or not bank_account.strip() or not ifsc_code.strip():
        missing.append("Complete Bank Details")
    if not aadhaar_file:
        missing.append("Aadhaar Upload")
    if not income_file:
        missing.append("Income Certificate Upload")
    if len(other_docs) == 0:
        missing.append("Supporting Documents")
    score = max(0, 100 - (len(missing) * 12))
    return score, missing


def render_ssp_integration_panel(
    name: str,
    aadhaar: str,
    course: str,
    bank_name: str,
    bank_account: str,
    ifsc_code: str,
    mobile_number: str,
    email_id: str,
    sslc_number: str,
    rd_number: str,
    district_address: str,
    college_registration_number: str,
    aadhaar_file,
    income_file,
    other_docs,
) -> None:
    score, missing = build_ssp_readiness(
        name,
        aadhaar,
        course,
        bank_name,
        bank_account,
        ifsc_code,
        mobile_number,
        email_id,
        sslc_number,
        rd_number,
        district_address,
        college_registration_number,
        aadhaar_file,
        income_file,
        other_docs,
    )
    st.markdown("#### Karnataka SSP Portal Integration")
    st.markdown(
        f"""
        <div class="section-card">
            <div class="gov-card-title">SSP Pre-Submission Readiness</div>
            <div class="gov-card-body">
                This section prepares the student for the Karnataka State Scholarship Portal (SSP) Post Matric application flow.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    score_col1, score_col2 = st.columns(2)
    score_col1.metric("SSP Readiness Score", f"{score}%")
    score_col2.metric("Portal Handoff", "Ready" if score >= 75 else "Needs Attention")
    st.progress(score / 100 if score else 0.0, text=f"SSP readiness: {score}%")
    if missing:
        st.warning("Complete these before moving to SSP: " + ", ".join(missing))
    else:
        st.success("Core local checks look complete for SSP portal handoff.")

    with st.expander("SSP Required Information Checklist", expanded=True):
        for field_name in SSP_REQUIRED_FIELDS:
            st.write(f"- {field_name}")

    st.link_button("Proceed to Karnataka SSP Portal", SSP_PORTAL_URL, use_container_width=True)


def render_sidebar() -> None:
    st.sidebar.markdown("### Portal Access")
    if st.session_state.admin_logged_in:
        st.sidebar.success("Admin session active")
        if st.sidebar.button("Logout"):
            st.session_state.admin_logged_in = False
            st.rerun()
        return
    with st.sidebar.form("admin_login_form"):
        username = st.text_input("Admin Username")
        password = st.text_input("Admin Password", type="password")
        submitted = st.form_submit_button("Login")
    if submitted:
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            st.session_state.admin_logged_in = True
            st.sidebar.success("Login successful")
            st.rerun()
        else:
            st.sidebar.error("Invalid admin username or password")


def get_selected_scholarship() -> dict:
    selected_id = st.session_state.selected_scholarship_id
    for scholarship in PORTAL_SCHOLARSHIPS:
        if scholarship["scholarship_id"] == selected_id:
            return scholarship
    return PORTAL_SCHOLARSHIPS[0]


def select_scholarship(scholarship_id: str) -> None:
    st.session_state.selected_scholarship_id = scholarship_id


def render_portal_header() -> None:
    st.markdown(
        """
        <div class="portal-hero">
            <div class="portal-kicker">Government Scholarship Services</div>
            <div class="portal-title">National Scholarship Portal</div>
            <div class="portal-subtitle">
                Smart Matching System for scholarship discovery, online application submission, application tracking, and administrative review.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_scholarship_cards(filtered_scholarships: list[dict], apply_prefix: str) -> None:
    for scholarship in filtered_scholarships:
        st.markdown(
            f"""
            <div class="gov-card">
                <div class="gov-card-title">{scholarship['name']}</div>
                <div class="gov-card-meta">Scholarship ID: {scholarship['scholarship_id']} | Deadline: {scholarship['deadline']}</div>
                <div class="gov-card-body">{scholarship['description']}</div>
                <div class="gov-chip-row">
                    <span class="gov-chip">Amount up to Rs. {scholarship['amount']:,}</span>
                    <span class="gov-chip gov-chip-neutral">{scholarship['category']}</span>
                    <span class="gov-chip gov-chip-neutral">{scholarship['level']}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        action_col1, action_col2 = st.columns([1, 1])
        with action_col1:
            if st.button("Apply Now", key=f"{apply_prefix}_apply_{scholarship['scholarship_id']}"):
                select_scholarship(scholarship["scholarship_id"])
                st.success(f"{scholarship['name']} selected. Complete the application form below.")
        with action_col2:
            st.link_button("Redirect to Official Website", scholarship["official_url"], use_container_width=True)


def build_smart_profile(name: str, marks: float, income: float, course: str, level: str) -> dict:
    if income <= 250000:
        income_bracket = "low"
    elif income <= 500000:
        income_bracket = "lower-middle"
    elif income <= 1000000:
        income_bracket = "middle"
    else:
        income_bracket = "upper-middle"
    return {
        "student_name": name.strip() or "Student",
        "grades": float(marks),
        "field": normalize_field_text(build_effective_field_text("Custom", course.strip())),
        "country": normalize_country_text(build_effective_country_text("India", "")),
        "study_level": normalize_study_level_text(build_effective_study_level_text(level, "")),
        "applicant_type": normalize_applicant_type_text("student applicant"),
        "income_bracket": income_bracket,
        "source_name": "All",
        "result_count": 5,
    }


def render_smart_match_results() -> None:
    results = st.session_state.smart_match_results
    if not results:
        return
    st.markdown("#### Smart Matching System Recommendations")
    if st.session_state.smart_match_status:
        st.caption(st.session_state.smart_match_status)
    for index, match in enumerate(results):
        st.markdown(
            f"""
            <div class="gov-card">
                <div class="gov-card-title">{match['title']}</div>
                <div class="gov-card-meta">Fit Score: {match['fit_score']} | Deadline: {match['deadline']} | Source: {match['source_name']}</div>
                <div class="gov-card-body">{match['snippet'] or 'Recommended by the Smart Matching System based on the applicant profile.'}</div>
                <div class="gov-chip-row">
                    <span class="gov-chip">Status: {match['deadline_status']}</span>
                    <span class="gov-chip gov-chip-neutral">{match['source_confidence']}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Use For Application", key=f"smart_apply_{index}_{match['title']}"):
                local_match = {
                    "scholarship_id": f"SMART-{index + 1}",
                    "name": match["title"],
                    "category": "Smart Match",
                    "amount": estimate_scholarship_amount(80, 300000),
                    "level": "Recommended",
                    "income_limit": 9999999,
                    "marks_min": 0,
                    "description": match["snippet"] or "Profile-based recommendation from the Smart Matching System.",
                    "deadline": match["deadline"],
                    "official_url": match["url"],
                }
                st.session_state.selected_scholarship_id = local_match["scholarship_id"]
                if not any(item["scholarship_id"] == local_match["scholarship_id"] for item in PORTAL_SCHOLARSHIPS):
                    PORTAL_SCHOLARSHIPS.append(local_match)
                st.success("Recommendation moved into Apply Scholarship.")
        with col2:
            st.link_button("Redirect to Official Website", match["url"], use_container_width=True)


def render_apply_tab() -> None:
    selected_scholarship = get_selected_scholarship()
    st.markdown("### Apply Scholarship")
    scholarship_options = {f"{item['name']} ({item['scholarship_id']})": item["scholarship_id"] for item in PORTAL_SCHOLARSHIPS}
    selected_label = st.selectbox(
        "Select Scholarship Scheme",
        options=list(scholarship_options.keys()),
        index=list(scholarship_options.values()).index(selected_scholarship["scholarship_id"]),
    )
    select_scholarship(scholarship_options[selected_label])
    selected_scholarship = get_selected_scholarship()

    st.markdown(
        f"""
        <div class="section-card">
            <div class="gov-card-title">{selected_scholarship['name']}</div>
            <div class="gov-card-meta">Deadline: {selected_scholarship['deadline']} | Income Limit: Rs. {selected_scholarship['income_limit']:,}</div>
            <div class="gov-card-body">{selected_scholarship['description']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.info("This portal stores and tracks your application locally. Final submission to the government portal must be completed on the official website.")
    st.link_button("Open Official Government Scholarship Website", selected_scholarship["official_url"], use_container_width=True)

    with st.form("application_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            name = st.text_input("Applicant Name")
            aadhaar = st.text_input("Aadhaar Number", max_chars=12)
            income = st.number_input("Annual Family Income", min_value=0.0, step=1000.0, format="%.2f")
            marks = st.number_input("Marks Percentage", min_value=0.0, max_value=100.0, step=0.1, format="%.2f")
            course = st.text_input("Course")
        with col2:
            bank_name = st.text_input("Bank Name")
            bank_account = st.text_input("Bank Account Number")
            ifsc_code = st.text_input("IFSC Code")
            mobile_number = st.text_input("Mobile Number")
            email_id = st.text_input("Email ID")
        with col3:
            sslc_number = st.text_input("SSLC Registration Number")
            rd_number = st.text_input("Caste And Income Certificate RD Number")
            district_address = st.text_area("District / Taluk / Address", height=110)
            college_registration_number = st.text_input("College Registration Number")
            aadhaar_file = st.file_uploader("Upload Aadhaar", type=["pdf", "png", "jpg", "jpeg"], key="aadhaar_upload")
            income_file = st.file_uploader("Upload Income Certificate", type=["pdf", "png", "jpg", "jpeg"], key="income_upload")
            other_docs = st.file_uploader("Upload Supporting Documents", type=["pdf", "png", "jpg", "jpeg"], accept_multiple_files=True, key="supporting_docs")

        estimated_amount = estimate_scholarship_amount(marks, income)
        status_label, eligibility_note = determine_eligibility(marks, income)
        info_col1, info_col2 = st.columns(2)
        info_col1.metric("Estimated Scholarship Amount", f"Rs. {estimated_amount:,}")
        info_col2.metric("Eligibility Status", status_label)
        st.caption(eligibility_note)
        action_col1, action_col2 = st.columns(2)
        with action_col1:
            review_clicked = st.form_submit_button("Run Smart Eligibility Review")
        with action_col2:
            submitted = st.form_submit_button("Submit Application")
        document_check_clicked = st.form_submit_button("Run Smart Document Verification")

    if review_clicked:
        profile = build_smart_profile(name, marks, income, course or "general studies", "Undergraduate")
        tracker_context = [
            {
                "scholarship": selected_scholarship["name"],
                "deadline": selected_scholarship["deadline"],
                "deadline_iso": selected_scholarship["deadline"],
                "status": "Upcoming",
                "source_name": "Government Portal",
                "url": selected_scholarship["official_url"],
            }
        ]
        question = (
            f"Review this scholarship application before submission. Aadhaar uploaded: {'Yes' if aadhaar_file else 'No'}. "
            f"Income certificate uploaded: {'Yes' if income_file else 'No'}. "
            f"Supporting documents count: {len(other_docs)}. "
            "Tell the applicant whether they appear eligible, what may be missing, and what to check before final submission."
        )
        with st.spinner("Running Smart Eligibility Review..."):
            response = student_chat_response(profile, tracker_context, question, [])
        st.session_state.smart_review_message = response["answer"]

    if st.session_state.smart_review_message:
        st.markdown("#### Smart Eligibility Review")
        st.markdown(
            f"""
            <div class="section-card">
                <div class="gov-card-body">{st.session_state.smart_review_message}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if document_check_clicked:
        documents_present = []
        documents_missing = []
        document_flags = {
            "Aadhaar Document": bool(aadhaar_file),
            "Income Certificate": bool(income_file),
            "Supporting Documents": len(other_docs) > 0,
            "Bank Details": bool(bank_name.strip() and bank_account.strip() and ifsc_code.strip()),
        }
        for label, available in document_flags.items():
            if available:
                documents_present.append(label)
            else:
                documents_missing.append(label)
        profile = build_smart_profile(name, marks, income, course or "general studies", "Undergraduate")
        tracker_context = [
            {
                "scholarship": selected_scholarship["name"],
                "deadline": selected_scholarship["deadline"],
                "deadline_iso": selected_scholarship["deadline"],
                "status": "Upcoming",
                "source_name": "Government Portal",
                "url": selected_scholarship["official_url"],
            }
        ]
        question = (
            f"Verify application documents for scholarship submission. Present documents: {', '.join(documents_present) or 'None'}. "
            f"Missing documents: {', '.join(documents_missing) or 'None'}. "
            "Give a short verification summary, tell whether the application is ready, and list immediate document actions."
        )
        with st.spinner("Running Smart Document Verification..."):
            response = student_chat_response(profile, tracker_context, question, [])
        st.session_state.smart_document_message = response["answer"]
        readiness_score = 100
        if not aadhaar_file:
            readiness_score -= 25
        if not income_file:
            readiness_score -= 25
        if len(other_docs) == 0:
            readiness_score -= 20
        if not all([name.strip(), aadhaar.strip(), course.strip(), bank_name.strip(), bank_account.strip(), ifsc_code.strip()]):
            readiness_score -= 20
        if len(aadhaar.strip()) != 12 or not aadhaar.isdigit():
            readiness_score -= 10
        readiness_score = max(readiness_score, 0)
        if readiness_score >= 85:
            readiness_label = "Ready for Submission"
        elif readiness_score >= 60:
            readiness_label = "Needs Minor Updates"
        else:
            readiness_label = "Not Ready"
        st.session_state.pre_submission_summary = {
            "score": readiness_score,
            "label": readiness_label,
            "missing": documents_missing,
        }

    if st.session_state.smart_document_message:
        st.markdown("#### Smart Document Verification")
        st.markdown(
            f"""
            <div class="section-card">
                <div class="gov-card-body">{st.session_state.smart_document_message}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if st.session_state.pre_submission_summary:
        summary = st.session_state.pre_submission_summary
        st.markdown("#### Pre-Submission Checklist")
        score_col1, score_col2 = st.columns(2)
        score_col1.metric("Portal Readiness Score", f"{summary['score']}%")
        score_col2.metric("Submission Readiness", summary["label"])
        st.progress(summary["score"] / 100 if summary["score"] else 0.0, text=f"Checklist score: {summary['score']}%")
        if summary["missing"]:
            st.warning("Pending items: " + ", ".join(summary["missing"]))
        else:
            st.success("All key document and field checks look complete for submission.")
            st.link_button("Proceed To Official Portal Submission", selected_scholarship["official_url"], use_container_width=True)

    render_ssp_integration_panel(
        name,
        aadhaar,
        course,
        bank_name,
        bank_account,
        ifsc_code,
        mobile_number,
        email_id,
        sslc_number,
        rd_number,
        district_address,
        college_registration_number,
        aadhaar_file,
        income_file,
        other_docs,
    )

    if not submitted:
        return
    if not all([
        name.strip(),
        aadhaar.strip(),
        course.strip(),
        bank_name.strip(),
        bank_account.strip(),
        ifsc_code.strip(),
        mobile_number.strip(),
        email_id.strip(),
        sslc_number.strip(),
        rd_number.strip(),
        district_address.strip(),
        college_registration_number.strip(),
    ]):
        st.error("Please complete all mandatory application fields.")
        return
    if len(aadhaar.strip()) != 12 or not aadhaar.isdigit():
        st.error("Aadhaar number must be 12 digits.")
        return

    with st.spinner("Submitting application to scholarship portal..."):
        record = build_application_record(
            {
                "name": name.strip(),
                "aadhaar": aadhaar.strip(),
                "income": income,
                "marks": marks,
                "course": course.strip(),
                "bank_name": bank_name.strip(),
                "bank_account": bank_account.strip(),
                "ifsc_code": ifsc_code.strip().upper(),
                "mobile_number": mobile_number.strip(),
                "email_id": email_id.strip(),
                "sslc_number": sslc_number.strip(),
                "rd_number": rd_number.strip(),
                "district_address": district_address.strip(),
                "college_registration_number": college_registration_number.strip(),
                "aadhaar_uploaded": "Yes" if aadhaar_file else "No",
                "income_certificate_uploaded": "Yes" if income_file else "No",
                "documents_uploaded": len(other_docs),
            },
            selected_scholarship,
        )
        save_application(record)
    st.success("Application Submitted")
    st.markdown(status_badge(record["status"]), unsafe_allow_html=True)
    st.info(f"Application ID: {record['application_id']}")
    st.warning("Local submission completed. To finish the real application, continue on the official government portal.")
    st.link_button("Continue On Official Website", selected_scholarship["official_url"], use_container_width=True)
    st.link_button("Continue On Karnataka SSP Portal", SSP_PORTAL_URL, use_container_width=True)


def render_find_scholarships_tab() -> None:
    st.markdown("### Find Scholarships")
    st.markdown("#### Smart Matching System")
    with st.form("smart_matching_form"):
        col1, col2 = st.columns(2)
        with col1:
            applicant_name = st.text_input("Applicant Name", key="smart_name")
            marks = st.number_input("Marks Percentage", min_value=0.0, max_value=100.0, value=80.0, step=0.1, key="smart_marks")
            course = st.text_input("Course / Field", key="smart_course")
        with col2:
            income = st.number_input("Annual Family Income", min_value=0.0, value=300000.0, step=1000.0, key="smart_income")
            level = st.selectbox("Study Level", ["Undergraduate", "Masters", "PhD"], key="smart_level")
        smart_submitted = st.form_submit_button("Run Smart Matching")

    if smart_submitted:
        profile = build_smart_profile(applicant_name, marks, income, course or "general studies", level)
        with st.spinner("Processing scholarship recommendations through Smart Matching System..."):
            payload = ai_ranked_matches(profile)
        st.session_state.smart_match_results = payload["matches"]
        st.session_state.smart_match_status = payload["agent_status"]
        if payload["matches"]:
            st.success("Recommendations generated successfully.")
        else:
            st.warning("No recommendations were returned for the current profile.")

    render_smart_match_results()

    filter_col1, filter_col2 = st.columns(2)
    with filter_col1:
        category_filter = st.selectbox("Filter by Category", ["All"] + sorted({item["category"] for item in PORTAL_SCHOLARSHIPS}))
    with filter_col2:
        level_filter = st.selectbox("Filter by Level", ["All"] + sorted({item["level"] for item in PORTAL_SCHOLARSHIPS}))

    filtered = []
    for scholarship in PORTAL_SCHOLARSHIPS:
        if category_filter != "All" and scholarship["category"] != category_filter:
            continue
        if level_filter != "All" and scholarship["level"] != level_filter:
            continue
        filtered.append(scholarship)

    listing_df = pd.DataFrame(filtered)[["scholarship_id", "name", "category", "level", "amount", "deadline"]]
    listing_df = listing_df.rename(columns={"amount": "max_amount"})
    st.dataframe(listing_df, use_container_width=True)
    render_scholarship_cards(filtered, "find")


def render_my_applications_tab() -> None:
    st.markdown("### My Applications")
    applications = load_applications()
    if not applications:
        st.info("No scholarship applications have been submitted yet.")
        return
    applications_df = pd.DataFrame(applications)
    view_df = applications_df[["name", "scholarship", "status", "amount", "date"]]
    st.dataframe(view_df, use_container_width=True)


def render_track_status_tab() -> None:
    st.markdown("### Track Status")
    applications = load_applications()
    if not applications:
        st.info("No applications available for status tracking.")
        return

    labels = [f"{item['application_id']} - {item['name']} - {item['scholarship']}" for item in applications]
    selected_label = st.selectbox("Select Application", options=labels)
    selected_item = applications[labels.index(selected_label)]
    detail_col1, detail_col2, detail_col3 = st.columns(3)
    detail_col1.metric("Applicant", selected_item["name"])
    detail_col2.metric("Estimated Amount", f"Rs. {int(float(selected_item['amount'])):,}")
    detail_col3.markdown(status_badge(selected_item["status"]), unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="section-card">
            <div class="gov-card-title">{selected_item['scholarship']}</div>
            <div class="gov-card-meta">Application Date: {selected_item['date']} | Course: {selected_item['course']}</div>
            <div class="gov-card-body">
                Current Status: {selected_item['status']}<br/>
                Portal Note: {selected_item.get('review_note', 'Application Submitted')}<br/>
                Documents Uploaded: Aadhaar - {selected_item.get('aadhaar_uploaded', 'No')}, Income Certificate - {selected_item.get('income_certificate_uploaded', 'No')}, Supporting Documents - {selected_item.get('documents_uploaded', 0)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_timeline(selected_item["status"])
    payment_col1, payment_col2 = st.columns(2)
    payment_col1.metric("Payment Status", selected_item.get("payment_status", "Not Initiated"))
    payment_col2.metric("Payment Reference", selected_item.get("payment_reference", "") or "Awaiting Reference")
    st.markdown(
        f"""
        <div class="section-card">
            <div class="gov-card-title">Payment Status</div>
            <div class="gov-card-body">
                Current Payment Status: {selected_item.get('payment_status', 'Not Initiated')}<br/>
                Payment Reference: {selected_item.get('payment_reference', '') or 'Awaiting Reference Generation'}<br/>
                Sanctioned Amount: Rs. {int(float(selected_item['amount'])):,}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.link_button("Redirect to Official Website", selected_item["official_url"])


def build_chat_profile_from_application(application: dict) -> dict:
    income_value = float(application.get("income", 0) or 0)
    if income_value <= 250000:
        income_bracket = "low"
    elif income_value <= 500000:
        income_bracket = "lower-middle"
    elif income_value <= 1000000:
        income_bracket = "middle"
    else:
        income_bracket = "upper-middle"
    return {
        "student_name": application.get("name", "Student"),
        "grades": float(application.get("marks", 0) or 0),
        "field": normalize_field_text(build_effective_field_text("Custom", application.get("course", ""))),
        "country": normalize_country_text(build_effective_country_text("India", "")),
        "study_level": normalize_study_level_text(build_effective_study_level_text("Undergraduate", "")),
        "applicant_type": normalize_applicant_type_text("student applicant"),
        "income_bracket": income_bracket,
        "source_name": "All",
        "result_count": 5,
    }


def build_chat_context_from_applications(applications: list[dict], student_name: str) -> list[dict]:
    context = []
    for item in applications:
        if item.get("name") != student_name:
            continue
        context.append(
            {
                "scholarship": item.get("scholarship", ""),
                "deadline": item.get("date", ""),
                "deadline_iso": item.get("date", ""),
                "status": item.get("status", "Pending"),
                "source_name": "Government Portal",
                "url": item.get("official_url", ""),
                "payment_status": item.get("payment_status", "Not Initiated"),
                "payment_reference": item.get("payment_reference", ""),
                "aadhaar_uploaded": item.get("aadhaar_uploaded", "No"),
                "income_certificate_uploaded": item.get("income_certificate_uploaded", "No"),
                "documents_uploaded": item.get("documents_uploaded", "0"),
                "review_note": item.get("review_note", ""),
            }
        )
    return context


def render_student_personal_chatbot_tab() -> None:
    st.markdown("### Student Personal Chatbot")
    applications = load_applications()
    chat_mode = st.radio(
        "Chat Mode",
        options=["General Student Chat", "Application-Based Chat"],
        horizontal=True,
        index=0 if not applications else 1,
    )

    selected_application = None
    starter_question = None
    if chat_mode == "Application-Based Chat" and applications:
        applicant_labels = [f"{item['name']} - {item['application_id']}" for item in applications]
        selected_label = st.selectbox("Select Student Application Profile", options=applicant_labels)
        selected_application = applications[applicant_labels.index(selected_label)]
        profile = build_chat_profile_from_application(selected_application)
        tracker_context = build_chat_context_from_applications(applications, selected_application["name"])
    else:
        defaults = st.session_state.student_chat_profile
        with st.form("student_general_chat_profile_form"):
            col1, col2 = st.columns(2)
            with col1:
                chat_name = st.text_input("Student Name", value=defaults["name"])
                chat_marks = st.number_input("Marks Percentage", min_value=0.0, max_value=100.0, value=float(defaults["marks"]), step=0.1)
                chat_course = st.text_input("Course / Field", value=defaults["course"])
            with col2:
                chat_income = st.number_input("Annual Family Income", min_value=0.0, value=float(defaults["income"]), step=1000.0)
                chat_level = st.selectbox("Study Level", ["Undergraduate", "Masters", "PhD"], index=["Undergraduate", "Masters", "PhD"].index(defaults["level"]))
            profile_saved = st.form_submit_button("Update Chat Profile")
        if profile_saved:
            st.session_state.student_chat_profile = {
                "name": chat_name.strip(),
                "marks": float(chat_marks),
                "income": float(chat_income),
                "course": chat_course.strip(),
                "level": chat_level,
            }
            st.success("Chat profile updated.")
        defaults = st.session_state.student_chat_profile
        profile = build_smart_profile(defaults["name"], defaults["marks"], defaults["income"], defaults["course"] or "general studies", defaults["level"])
        tracker_context = []
    left_col, right_col = st.columns([1, 2], gap="large")

    with left_col:
        st.markdown('<div class="chat-sidebar-panel">', unsafe_allow_html=True)
        st.markdown('<div class="chat-panel-title">Student Workspace</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="chat-panel-subtitle">{"Application-aware assistance" if selected_application is not None else "General scholarship assistant before application"}</div>',
            unsafe_allow_html=True,
        )
        if selected_application is not None:
            st.markdown(
                f"""
                <div class="chat-profile-grid">
                    <div class="chat-profile-card"><div class="chat-profile-label">Student</div><div class="chat-profile-value">{selected_application["name"]}</div></div>
                    <div class="chat-profile-card"><div class="chat-profile-label">Course</div><div class="chat-profile-value">{selected_application["course"]}</div></div>
                    <div class="chat-profile-card"><div class="chat-profile-label">Status</div><div class="chat-profile-value">{selected_application["status"]}</div></div>
                    <div class="chat-profile-card"><div class="chat-profile-label">Payment</div><div class="chat-profile-value">{selected_application.get("payment_status", "Not Initiated")}</div></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                f"""
                <div class="chat-chip-row">
                    <span class="chat-chip">Reference: {selected_application.get("payment_reference", "") or "Awaiting Reference"}</span>
                    <span class="chat-chip">Documents: {selected_application.get("documents_uploaded", 0)}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            defaults = st.session_state.student_chat_profile
            st.markdown(
                f"""
                <div class="chat-profile-grid">
                    <div class="chat-profile-card"><div class="chat-profile-label">Student</div><div class="chat-profile-value">{defaults["name"] or "Not Set"}</div></div>
                    <div class="chat-profile-card"><div class="chat-profile-label">Course</div><div class="chat-profile-value">{defaults["course"] or "General"}</div></div>
                    <div class="chat-profile-card"><div class="chat-profile-label">Marks</div><div class="chat-profile-value">{defaults["marks"]}</div></div>
                    <div class="chat-profile-card"><div class="chat-profile-label">Level</div><div class="chat-profile-value">{defaults["level"]}</div></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("#### Quick Prompts")
        prompt_col1, prompt_col2 = st.columns(2)
        if prompt_col1.button("Check Status", key="student_chat_status", use_container_width=True):
            starter_question = "Explain my current application status and what I should do next."
        if prompt_col2.button("Missing Documents", key="student_chat_documents", use_container_width=True):
            starter_question = "Tell me if my documents look complete and what I may still need."
        if st.button("Next Steps", key="student_chat_next_steps", use_container_width=True):
            starter_question = "What are my next best steps for this scholarship application?"
        if st.button("Clear Conversation", key="clear_student_chat_history", use_container_width=True):
            st.session_state.student_chat_messages = []
            st.rerun()

        if selected_application is not None:
            st.markdown("#### Portal Message Generator")
            selected_message = st.selectbox(
                "Choose Notice Type",
                ["Status Explanation", "Document Reminder", "Approval Notice", "Payment Notice"],
                key="portal_notice_type",
            )
            if st.button("Generate Portal Notice", key="generate_portal_notice", use_container_width=True):
                generated_message = generate_portal_message(selected_application, selected_message)
                st.text_area("Portal Notice", value=generated_message, height=180, key=f"generated_message_{selected_message}")
        st.markdown("</div>", unsafe_allow_html=True)

    with right_col:
        st.markdown(
            """
            <div class="chat-main-panel">
                <div class="chat-panel-title">Student Personal Chatbot</div>
                <div class="chat-panel-subtitle">Ask about scholarships, eligibility, documents, status, payment, and next steps.</div>
                <div class="chat-message-shell">
            """,
            unsafe_allow_html=True,
        )
        for message in st.session_state.student_chat_messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        if not st.session_state.student_chat_messages:
            st.markdown(
                """
                <div class="gov-card-body">
                    Start a conversation to get scholarship guidance, document help, application updates, or payment information.
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown("</div></div>", unsafe_allow_html=True)

    question = starter_question or st.chat_input("Ask about your application, documents, status, or scholarship next steps")
    if not question:
        return

    st.session_state.student_chat_messages.append({"role": "user", "content": question})
    with right_col:
        with st.chat_message("user"):
            st.markdown(question)

    with st.spinner("Generating portal guidance..."):
        response = student_chat_response(profile, tracker_context, question, st.session_state.student_chat_messages[:-1])
    answer = response["answer"]
    st.session_state.student_chat_messages.append({"role": "assistant", "content": answer})
    with right_col:
        with st.chat_message("assistant"):
            st.markdown(answer)
            if response["agent_used"]:
                st.caption(f"AI agent active via Groq model `{response['agent_model']}`.")
            else:
                st.caption(response["agent_status"])


def render_admin_dashboard_tab() -> None:
    st.markdown("### Admin Dashboard")
    if not st.session_state.admin_logged_in:
        st.warning("Admin login required to access the dashboard.")
        return

    applications = load_applications()
    submissions = load_submissions()

    metric_col1, metric_col2, metric_col3 = st.columns(3)
    metric_col1.metric("Total Applications", len(applications))
    metric_col2.metric("Approved", sum(1 for item in applications if item.get("status") == "Approved"))
    metric_col3.metric("Rejected", sum(1 for item in applications if item.get("status") == "Rejected"))

    if applications:
        applications_df = pd.DataFrame(applications)
        st.dataframe(applications_df, use_container_width=True)
        st.download_button(
            "Download Applications CSV",
            data=APPLICATION_FILE.read_bytes(),
            file_name=APPLICATION_FILE.name,
            mime="text/csv",
        )

        labels = [f"{idx + 1}. {item['name']} - {item['scholarship']}" for idx, item in enumerate(applications)]
        selected_label = st.selectbox("Select Application For Review", options=labels)
        row_index = labels.index(selected_label)
        selected_application = applications[row_index]
        review_col1, review_col2, review_col3 = st.columns(3)
        with review_col1:
            if st.button("Mark Under Review", use_container_width=True):
                update_application_status(row_index, "Under Review")
                st.info("Application moved to under review.")
                st.rerun()
        with review_col2:
            if st.button("Approve Application", use_container_width=True):
                update_application_status(row_index, "Approved")
                st.success("Application approved.")
                st.rerun()
        with review_col3:
            if st.button("Reject Application", use_container_width=True):
                update_application_status(row_index, "Rejected")
                st.error("Application rejected.")
                st.rerun()
        if selected_application.get("status") == "Approved":
            st.markdown("#### Payment Processing")
            payment_reference = st.text_input(
                "Payment Reference Number",
                value=selected_application.get("payment_reference", ""),
                key=f"payment_reference_{row_index}",
            )
            payment_col1, payment_col2 = st.columns(2)
            with payment_col1:
                if st.button("Mark Pending Disbursement", use_container_width=True):
                    update_payment_status(row_index, "Pending Disbursement", payment_reference)
                    st.info("Payment marked as pending disbursement.")
                    st.rerun()
            with payment_col2:
                if st.button("Mark Disbursed", use_container_width=True):
                    update_payment_status(row_index, "Disbursed", payment_reference or f"PAY-{row_index + 1:04d}")
                    st.success("Payment marked as disbursed.")
                    st.rerun()
    else:
        st.info("No scholarship applications received yet.")

    if submissions:
        st.markdown("#### Student Intake Records")
        st.dataframe(pd.DataFrame(submissions), use_container_width=True)
        st.download_button("Download Student Records CSV", data=DATA_FILE.read_bytes(), file_name=DATA_FILE.name, mime="text/csv")


def main() -> None:
    init_state()
    inject_portal_styles()
    render_sidebar()
    render_portal_header()

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
        ["Apply Scholarship", "Find Scholarships", "My Applications", "Track Status", "Student Personal Chatbot", "Admin Dashboard"]
    )
    with tab1:
        render_apply_tab()
    with tab2:
        render_find_scholarships_tab()
    with tab3:
        render_my_applications_tab()
    with tab4:
        render_track_status_tab()
    with tab5:
        render_student_personal_chatbot_tab()
    with tab6:
        render_admin_dashboard_tab()


if __name__ == "__main__":
    main()
