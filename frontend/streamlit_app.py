import re
import requests
import streamlit as st

# Backend API base URL (FastAPI)
API_BASE_URL = "http://127.0.0.1:8000"

# Initial demo employee IDs provided for selection
DEMO_EMPLOYEE_IDS = ["E1001", "E1002", "E1003"]
CUSTOM_ID_OPTION = "Enter another ID..."


def apply_custom_styles():
    """Apply clean, light-themed corporate HR styling."""
    st.markdown(
        """
        <style>
            /* Light background and clean typography */
            .stApp {
                background-color: #F8FAFC;
                color: #0F172A;
                font-family: "Inter", "Segoe UI", Roboto, sans-serif;
            }

            /* Sidebar styling */
            [data-testid="stSidebar"] {
                background-color: #FFFFFF;
                border-right: 1px solid #E2E8F0;
            }

            /* Main header banner */
            .nimbus-header {
                background: linear-gradient(135deg, #EFF6FF 0%, #FFFFFF 100%);
                border: 1px solid #DBEAFE;
                border-left: 5px solid #2563EB;
                border-radius: 12px;
                padding: 1.25rem 1.5rem;
                margin-bottom: 1rem;
            }

            .nimbus-title {
                color: #1E3A8A;
                font-size: 1.65rem;
                font-weight: 700;
                margin: 0 0 0.25rem 0;
            }

            .nimbus-subtitle {
                color: #475569;
                font-size: 0.95rem;
                margin: 0;
            }

            /* Sidebar employee profile card */
            .profile-card {
                background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
                padding: 0.9rem 1rem;
                margin: 0.5rem 0 1rem 0;
            }

            .profile-label {
                color: #64748B;
                font-size: 0.75rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.04em;
                margin-bottom: 0.15rem;
            }

            .profile-value {
                color: #0F172A;
                font-size: 0.95rem;
                font-weight: 600;
                margin-bottom: 0.6rem;
            }

            .profile-value:last-child {
                margin-bottom: 0;
            }

            /* Welcome box shown when chat history is empty */
            .welcome-card {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                padding: 1.25rem 1.5rem;
                margin-bottom: 1rem;
                box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
            }

            /* Rounded chat messages */
            [data-testid="stChatMessage"] {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                padding: 0.85rem 1rem;
                margin-bottom: 0.65rem;
                box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
            }

            /* Citations box below assistant answers */
            .sources-box {
                background-color: #EFF6FF;
                border: 1px solid #BFDBFE;
                border-radius: 8px;
                padding: 0.65rem 0.9rem;
                margin-top: 0.6rem;
                font-size: 0.88rem;
                color: #1E3A8A;
            }

            /* Subtle button styling with blue accent and hover effect */
            .stButton > button {
                border-radius: 8px;
                border: 1px solid #CBD5E1;
                font-weight: 500;
                transition: all 0.15s ease-in-out;
            }

            .stButton > button:hover {
                border-color: #2563EB;
                color: #1D4ED8;
                background-color: #EFF6FF;
            }

            /* Primary button accent */
            .stButton > button[kind="primary"] {
                background-color: #2563EB;
                border-color: #2563EB;
                color: #FFFFFF;
            }

            .stButton > button[kind="primary"]:hover {
                background-color: #1D4ED8;
                border-color: #1D4ED8;
                color: #FFFFFF;
            }

            /* Expander styling for policy search results */
            [data-testid="stExpander"] {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
                margin-bottom: 0.5rem;
            }

            /* Demo notice text */
            .demo-note {
                color: #64748B;
                font-size: 0.8rem;
                line-height: 1.35;
                margin-top: 0.25rem;
            }

                        /* Sidebar text */
            [data-testid="stSidebar"] {
                background-color: #FFFFFF !important;
            }

            [data-testid="stSidebar"] h1,
            [data-testid="stSidebar"] h2,
            [data-testid="stSidebar"] h3,
            [data-testid="stSidebar"] p,
            [data-testid="stSidebar"] label,
            [data-testid="stSidebar"] span {
                color: #1E293B !important;
            }

            /* Employee selector */
            [data-testid="stSidebar"] [data-baseweb="select"] > div {
                background-color: #FFFFFF !important;
                border: 1px solid #CBD5E1 !important;
                border-radius: 8px !important;
            }

            /* Chat message cards */
            [data-testid="stChatMessage"] {
                background-color: #FFFFFF !important;
                color: #1E293B !important;
                border: 1px solid #E2E8F0 !important;
                border-radius: 12px !important;
            }

            /* Chat message text: target Markdown content, not every nested div */
            [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
            [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p,
            [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] li,
            [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] strong,
            [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] em,
            [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h1,
            [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h2,
            [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h3 {
                color: #1E293B !important;
                -webkit-text-fill-color: #1E293B !important;
                opacity: 1 !important;
            }

            /* Chat input */
            [data-testid="stChatInput"] textarea {
                background-color: #FFFFFF !important;
                color: #1E293B !important;
                -webkit-text-fill-color: #1E293B !important;
                border: 1px solid #CBD5E1 !important;
                border-radius: 10px !important;
                opacity: 1 !important;
            }

            [data-testid="stChatInput"] textarea::placeholder {
                color: #64748B !important;
                -webkit-text-fill-color: #64748B !important;
                opacity: 1 !important;
            }

            [data-testid="stChatInput"] textarea:focus {
                border-color: #2563EB !important;
                box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.12) !important;
            }

            [data-testid="stChatInput"] button {
                background-color: #2563EB !important;
                color: #FFFFFF !important;
                border-radius: 8px !important;
            }

            /* Other text inputs */
            .stTextInput input {
                background-color: #FFFFFF !important;
                color: #1E293B !important;
                -webkit-text-fill-color: #1E293B !important;
                border: 1px solid #CBD5E1 !important;
            }

            /* Tabs */
            button[data-baseweb="tab"] p {
                color: #334155 !important;
                font-weight: 600 !important;
            }

            /* Buttons */
            .stButton > button {
                background-color: #FFFFFF !important;
                color: #1E293B !important;
                border: 1px solid #CBD5E1 !important;
                border-radius: 8px !important;
            }

            .stButton > button:hover {
                border-color: #2563EB !important;
                color: #1D4ED8 !important;
                background-color: #EFF6FF !important;
            }

            /* General page text */
            [data-testid="stAppViewContainer"] {
                color: #1E293B !important;
            }

            [data-testid="stAppViewContainer"] p,
            [data-testid="stAppViewContainer"] li {
                color: #1E293B;
            }

        </style>
        """,
        unsafe_allow_html=True,
    )


def init_session_state():
    """Initialize Streamlit session state variables once."""
    if "selected_employee_id" not in st.session_state:
        st.session_state.selected_employee_id = DEMO_EMPLOYEE_IDS[0]

    # Store separate conversation histories keyed by employee_id
    if "conversations" not in st.session_state:
        st.session_state.conversations = {}

    # Cache loaded employee profiles by employee_id
    if "employee_profiles" not in st.session_state:
        st.session_state.employee_profiles = {}

    # Store policy search results per employee_id
    if "search_results" not in st.session_state:
        st.session_state.search_results = {}


def parse_api_error(response):
    """Extract a readable error message from a FastAPI error response."""
    try:
        error_data = response.json()
        if isinstance(error_data, dict) and error_data.get("detail"):
            return str(error_data["detail"])
    except ValueError:
        pass

    return f"Request failed with status code {response.status_code}."


def api_request(method, endpoint, payload=None, timeout=60):
    """Send an HTTP request to FastAPI and return (data, error_message)."""
    url = f"{API_BASE_URL}{endpoint}"

    try:
        # Bypass environment proxy settings when calling the local FastAPI server
        with requests.Session() as session:
            session.trust_env = False
            response = session.request(
                method=method,
                url=url,
                json=payload,
                timeout=timeout,
            )
    except requests.exceptions.ConnectionError:
        return (
            None,
            f"Cannot connect to the backend API at {API_BASE_URL}. "
            "Please confirm that the FastAPI server is running.",
        )
    except requests.exceptions.Timeout:
        return (
            None,
            "The backend request timed out. Please try again in a moment.",
        )
    except requests.exceptions.RequestException:
        return (
            None,
            "An unexpected network error occurred while contacting the backend.",
        )

    if response.status_code >= 400:
        return None, parse_api_error(response)

    try:
        data = response.json()
    except ValueError:
        return None, "The backend returned an unexpected non-JSON response."

    if not isinstance(data, dict):
        return None, "The backend returned an unexpected response format."

    return data, None


def fetch_employee_profile(employee_id):
    """Fetch employee name, office, and employee_type from GET /employees/{employee_id}."""
    data, error = api_request("GET", f"/employees/{employee_id}", timeout=10)
    if error:
        return None, error

    required_fields = ("name", "office", "employee_type")
    if not all(field in data for field in required_fields):
        return None, "Employee profile response is missing expected fields."

    return {
        "name": data["name"],
        "office": data["office"],
        "employee_type": data["employee_type"],
    }, None


def send_chat_message(employee_id, message):
    """Send a user question to POST /chat and return the backend response."""
    payload = {
        "employee_id": employee_id,
        "message": message,
    }
    data, error = api_request("POST", "/chat", payload=payload, timeout=90)
    if error:
        return None, error

    if "answer" not in data or not isinstance(data["answer"], str):
        return None, "Chat response did not include a valid answer."

    return data, None


def search_policies(employee_id, query, top_k=5):
    """Query POST /search for hybrid-retrieved policy chunks."""
    payload = {
        "employee_id": employee_id,
        "query": query,
        "top_k": top_k,
    }
    data, error = api_request("POST", "/search", payload=payload, timeout=30)
    if error:
        return None, error

    if "results" not in data or not isinstance(data["results"], list):
        return None, "Policy search returned an unexpected response format."

    return data, None


def extract_citations(response_data, answer_text):
    """
    Extract policy citations returned by the backend without inventing any.

    Checks structured citation fields if present, or extracts document names
    (and nearby section labels) explicitly cited in the backend answer text.
    """
    citations = []
    seen = set()

    # 1. Support structured citations if the backend ever includes them
    raw_citations = response_data.get("citations") or response_data.get("sources")
    if isinstance(raw_citations, list):
        for item in raw_citations:
            if isinstance(item, dict):
                doc = item.get("source") or item.get("document") or ""
                section = item.get("section") or ""
                key = (doc, section)
                if doc and key not in seen:
                    seen.add(key)
                    citations.append({"document": doc, "section": section})

    if citations:
        return citations

    # 2. Extract actual policy document filenames mentioned in the backend answer
    doc_pattern = re.compile(r"([A-Za-z0-9_.-]+\.(?:pdf|docx|md))")
    section_pattern = re.compile(
        r"(Section\s+[\w.:-]+(?:\s*[–—:-]\s*[^.,;\n]+)?)",
        re.IGNORECASE,
    )

    for line in answer_text.splitlines():
        doc_matches = doc_pattern.findall(line)
        if not doc_matches:
            continue

        sec_match = section_pattern.search(line)
        if sec_match:
            section_text = re.sub(r'[“”"\'*]', "", sec_match.group(1)).strip()
        else:
            section_text = ""

        for doc_name in doc_matches:
            key = (doc_name, section_text)
            if key not in seen:
                seen.add(key)
                citations.append(
                    {
                        "document": doc_name,
                        "section": section_text,
                    }
                )

    return citations


def is_leave_preview_response(answer_text):
    """Detect when the backend returns a leave application preview awaiting UI confirmation."""
    normalized = answer_text.lower().replace("\u2011", "-")
    markers = (
        "confirm in the ui",
        "leave-request preview",
        "leave request preview",
        "confirmation_required",
    )
    return any(marker in normalized for marker in markers)


def render_citations(citations):
    """Display extracted backend policy citations cleanly."""
    if not citations:
        return

    lines = ["<strong>Sources:</strong>"]
    for item in citations:
        doc = item["document"]
        section = item["section"]
        if section:
            lines.append(f"<br>• <code>{doc}</code> — {section}")
        else:
            lines.append(f"<br>• <code>{doc}</code>")

    st.markdown(
        f'<div class="sources-box">{"".join(lines)}</div>',
        unsafe_allow_html=True,
    )


def format_employee_type(employee_type):
    """Format employee_type values like 'full_time' into readable labels."""
    return employee_type.replace("_", " ").title()


def render_sidebar():
    """Render branding, employee selector, profile card, and conversation controls."""
    with st.sidebar:
        st.markdown("## 🏢 Nimbus HR Assistant")
        st.caption("Internal HR Policy & Employee Support")
        st.divider()

        st.markdown("### Employee Selector")
        selected_option = st.selectbox(
            "Select Employee ID",
            options=DEMO_EMPLOYEE_IDS + [CUSTOM_ID_OPTION],
            index=0,
            help="Switch employees to test scoped policies and separate chat histories.",
        )

        if selected_option == CUSTOM_ID_OPTION:
            employee_id = st.text_input(
                "Enter Employee ID",
                value=st.session_state.selected_employee_id,
                placeholder="e.g., E1004",
            ).strip()
        else:
            employee_id = selected_option

        st.markdown(
            '<p class="demo-note">'
            "Note: This employee selector is for development and demo purposes only "
            "(not secure authentication)."
            "</p>",
            unsafe_allow_html=True,
        )

        st.session_state.selected_employee_id = employee_id

        # Fetch profile from GET /employees/{employee_id}
        profile = None
        profile_error = None

        if not employee_id:
            profile_error = "Please enter an Employee ID."
        else:
            if employee_id not in st.session_state.employee_profiles:
                with st.spinner("Loading employee profile..."):
                    fetched_profile, fetch_error = fetch_employee_profile(employee_id)
                if fetched_profile:
                    st.session_state.employee_profiles[employee_id] = fetched_profile
                else:
                    profile_error = fetch_error

            profile = st.session_state.employee_profiles.get(employee_id)

        st.markdown("### Employee Profile")
        if profile:
            st.markdown(
                f"""
                <div class="profile-card">
                    <div class="profile-label">Name</div>
                    <div class="profile-value">{profile["name"]}</div>
                    <div class="profile-label">Office</div>
                    <div class="profile-value">{profile["office"]}</div>
                    <div class="profile-label">Employee Type</div>
                    <div class="profile-value">{format_employee_type(profile["employee_type"])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.error(profile_error or "Unable to load employee profile.")

        st.divider()

        # Ensure conversation list exists for this employee ID
        if employee_id and employee_id not in st.session_state.conversations:
            st.session_state.conversations[employee_id] = []

        col1, col2 = st.columns(2)
        with col1:
            if st.button("New Chat", use_container_width=True, disabled=not employee_id):
                st.session_state.conversations[employee_id] = []
                st.session_state.search_results.pop(employee_id, None)
                st.rerun()
        with col2:
            if st.button("Clear Chat", use_container_width=True, disabled=not employee_id):
                st.session_state.conversations[employee_id] = []
                st.rerun()

        st.caption(f"Connected API: `{API_BASE_URL}`")

    return employee_id, profile


def render_chat_tab(employee_id, profile):
    """Render the HR assistant chat interface for the active employee."""
    if not employee_id or not profile:
        st.warning("Select a valid Employee ID in the sidebar to start chatting.")
        return

    history = st.session_state.conversations.setdefault(employee_id, [])

    if not history:
        st.markdown(
            f"""
            <div class="welcome-card">
                <strong>Welcome, {profile["name"]}!</strong><br>
                Ask me about HR policies applicable to your <strong>{profile["office"]}</strong> office
                and <strong>{format_employee_type(profile["employee_type"])}</strong> role.
                <br><br>
                <strong>Examples you can try:</strong>
                <ul>
                    <li>How many casual leaves do I have left?</li>
                    <li>Show me the upcoming holidays for my office.</li>
                    <li>What is the work-from-home policy?</li>
                    <li>What expenses are covered under the travel policy?</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Display conversation history for the currently selected employee only
    for msg in history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant":
                render_citations(msg.get("citations", []))
                if msg.get("is_leave_preview"):
                    st.info(
                        "Leave Preview Only: Saving a confirmed leave request requires a "
                        "backend confirmation endpoint (e.g., `confirm_leave_request` in "
                        "`tools.py`), which is not yet exposed in `api.py`."
                    )

    user_prompt = st.chat_input("Ask an HR question (policies, leave balance, holidays)...")
    if not user_prompt:
        return

    # 1. Display and save user message
    history.append({"role": "user", "content": user_prompt})
    with st.chat_message("user"):
        st.markdown(user_prompt)

    # 2. Call POST /chat with loading spinner
    with st.chat_message("assistant"):
        with st.spinner("Nimbus HR Assistant is checking policies and records..."):
            response_data, error = send_chat_message(employee_id, user_prompt)

        if error:
            st.error(error)
            return

        answer_text = response_data["answer"]
        citations = extract_citations(response_data, answer_text)
        leave_preview = is_leave_preview_response(answer_text)

        st.markdown(answer_text)
        render_citations(citations)

        if leave_preview:
            st.info(
                "Leave Preview Only: Saving a confirmed leave request requires a "
                "backend confirmation endpoint (e.g., `confirm_leave_request` in "
                "`tools.py`), which is not yet exposed in `api.py`."
            )

        history.append(
            {
                "role": "assistant",
                "content": answer_text,
                "citations": citations,
                "is_leave_preview": leave_preview,
            }
        )


def render_policy_search_tab(employee_id, profile):
    """Render the hybrid Policy Search section backed by POST /search."""
    st.markdown("### Search HR Policy Documents")
    st.caption(
        "Search active HR policies filtered for the selected employee's office and role."
    )

    if not employee_id or not profile:
        st.warning("Select a valid Employee ID in the sidebar to search policies.")
        return

    with st.form(key="policy_search_form"):
        col_query, col_topk = st.columns([4, 1])
        with col_query:
            query = st.text_input(
                "Policy search query",
                placeholder="e.g., work from home approval, maternity leave, travel reimbursement",
            )
        with col_topk:
            top_k = st.selectbox("Results", options=[3, 5, 10], index=1)

        submitted = st.form_submit_button("Search Policies", type="primary")

    if submitted:
        if not query.strip():
            st.error("Please enter a policy question or keywords to search.")
        else:
            with st.spinner("Searching HR policies..."):
                data, error = search_policies(employee_id, query.strip(), top_k=top_k)

            if error:
                st.error(error)
            else:
                st.session_state.search_results[employee_id] = data

    saved_search = st.session_state.search_results.get(employee_id)
    if not saved_search:
        return

    results = saved_search.get("results", [])
    total = saved_search.get("total_results", len(results))

    if total == 0:
        st.info("No matching policy sections were found for your query.")
        return

    st.success(f"Found {total} matching policy section(s) for \"{saved_search.get('query', '')}\".")

    for index, item in enumerate(results, start=1):
        source = item.get("source") or "Unknown Document"
        section = item.get("section") or "General"
        version = item.get("version") or "N/A"
        score = item.get("score")
        score_text = f"{score:.4f}" if isinstance(score, (int, float)) else "N/A"

        expander_title = f"{index}. {source} — {section} (Score: {score_text})"
        with st.expander(expander_title, expanded=(index == 1)):
            meta_col1, meta_col2, meta_col3 = st.columns(3)
            meta_col1.markdown(f"**Document:** `{source}`")
            meta_col2.markdown(f"**Section:** {section}")
            meta_col3.markdown(f"**Version:** {version} | **Score:** {score_text}")
            st.divider()
            st.markdown(item.get("content", ""))


def main():
    st.set_page_config(
        page_title="Nimbus HR Assistant",
        page_icon="🏢",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    apply_custom_styles()
    init_session_state()

    employee_id, profile = render_sidebar()

    st.markdown(
        """
        <div class="nimbus-header">
            <div class="nimbus-title">Nimbus HR Assistant</div>
            <p class="nimbus-subtitle">
                Ask questions about company HR policies, leave balances, office holidays,
                and leave request previews — grounded in official Nimbus Systems documents.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    chat_tab, search_tab = st.tabs(["💬 HR Chat", "🔍 Policy Search"])

    with chat_tab:
        render_chat_tab(employee_id, profile)

    with search_tab:
        render_policy_search_tab(employee_id, profile)


if __name__ == "__main__":
    main()
