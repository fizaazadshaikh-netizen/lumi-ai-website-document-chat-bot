
import streamlit as st
from api_client import APIClient


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Lumi AI",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# SESSION STATE
# =========================================================

defaults = {
    "api": None,
    "token": None,
    "email": None,
    "conversation_id": None,
    "active_tab": "Chat",
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

if st.session_state.api is None:
    st.session_state.api = APIClient()

api = st.session_state.api


# =========================================================
# DESIGN SYSTEM
# =========================================================

st.markdown("""
<style>

.stApp {
    background: #faf7ff;
    color: #302442;
    font-family: Inter, sans-serif;
}

.block-container {
    max-width: 1250px;
    padding: 2rem 2.5rem 3rem;
}

[data-testid="stSidebar"] {
    background: #f0e8ff;
    border-right: 1px solid #e2d5f5;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 2rem;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #563579 !important;
}

h1, h2, h3 {
    color: #4c326b !important;
    font-weight: 750 !important;
    letter-spacing: -0.5px;
}

p, label, li, .stMarkdown {
    color: #51465f;
}

.stCaption {
    color: #847590 !important;
}

/* BUTTONS */

.stButton > button,
.stFormSubmitButton > button,
[data-testid="stFormSubmitButton"] button {
    width: 100% !important;
    min-height: 45px !important;
    background: linear-gradient(110deg, #8152bd, #b76cba) !important;
    color: white !important;
    border: 1px solid transparent !important;
    border-radius: 13px !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    opacity: 1 !important;
    visibility: visible !important;
    box-shadow: 0 4px 12px rgba(129, 82, 189, 0.16);
}

.stButton > button *,
.stFormSubmitButton > button * {
    color: white !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: linear-gradient(110deg, #68409f, #9c55a8) !important;
    box-shadow: 0 6px 18px rgba(129, 82, 189, 0.25);
}

/* TEXT INPUTS */

.stTextInput input,
.stTextArea textarea {
    background: #ffffff !important;
    color: #302442 !important;
    -webkit-text-fill-color: #302442 !important;
    caret-color: #8051b1 !important;
    border: 1px solid #ded2ec !important;
    border-radius: 11px !important;
    min-height: 45px;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #9585a3 !important;
    -webkit-text-fill-color: #9585a3 !important;
    opacity: 1 !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #9869c6 !important;
    box-shadow: 0 0 0 2px rgba(152, 105, 198, 0.12) !important;
}

/* FORMS */

[data-testid="stForm"] {
    background: #ffffff;
    border: 1px solid #e9dff2;
    border-radius: 18px;
    padding: 24px;
    box-shadow: 0 8px 30px rgba(75, 45, 105, 0.05);
}

/* TABS */

.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
    border-bottom: 1px solid #e8ddef;
}

.stTabs [data-baseweb="tab"] {
    color: #78648d !important;
    font-weight: 650;
}

.stTabs [aria-selected="true"] {
    color: #7446a5 !important;
    border-bottom-color: #9d69c5 !important;
}

/* CARDS */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff;
    border: 1px solid #e9dff2;
    border-radius: 17px;
    padding: 10px;
}

/* CHAT MESSAGES */

[data-testid="stChatMessage"] {
    background: #ffffff !important;
    border: 1px solid #e9dff2;
    border-radius: 17px;
    padding: 16px;
    margin-bottom: 12px;
}

/* CHAT INPUT */

[data-testid="stChatInput"] {
    background: #ffffff !important;
    border: 1.5px solid #cdb5e5 !important;
    border-radius: 18px !important;
    box-shadow: 0 4px 15px rgba(120, 75, 160, 0.08) !important;
}

[data-testid="stChatInput"] textarea,
[data-testid="stChatInput"] input,
[data-testid="stChatInputTextArea"] {
    background: #ffffff !important;
    color: #302442 !important;
    -webkit-text-fill-color: #302442 !important;
    caret-color: #8051b1 !important;
    font-size: 16px !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #9585a3 !important;
    -webkit-text-fill-color: #9585a3 !important;
    opacity: 1 !important;
}

[data-testid="stChatInput"] button {
    background: #8152bd !important;
    color: white !important;
}

[data-testid="stChatInput"] button svg {
    fill: white !important;
    color: white !important;
}

/* FILE UPLOADER */

[data-testid="stFileUploader"] {
    background: #ffffff;
    border: 1.5px dashed #b99bd8;
    border-radius: 15px;
    padding: 16px;
}

/* MISC */

hr {
    border-color: #e8ddef;
}

a {
    color: #8051b1 !important;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# BRANDING
# =========================================================

def show_brand():
    st.html("""
    <div style="padding:25px 0 35px;text-align:center;">
        <div style="font-size:42px;color:#9866bd;">✿</div>
        <div style="
            font-size:46px;
            font-weight:800;
            letter-spacing:-1.5px;
            background:linear-gradient(90deg,#7548ad,#c26cbb);
            -webkit-background-clip:text;
            -webkit-text-fill-color:transparent;
        ">Lumi AI</div>
        <div style="
            color:#887497;
            font-size:12px;
            font-weight:600;
            letter-spacing:2px;
            margin-top:8px;
        ">YOUR PERSONAL DOCUMENT INTELLIGENCE</div>
    </div>
    """)


def show_section_header(title, description):
    st.markdown(f"""
    <div style="margin-bottom:22px;">
        <h2 style="margin-bottom:5px;">{title}</h2>
        <p style="color:#887497;margin-top:0;">{description}</p>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# AUTHENTICATION
# =========================================================

def show_authentication():

    show_brand()

    _, center, _ = st.columns([1, 1.35, 1])

    with center:

        st.markdown("""
        <div style="text-align:center;margin-bottom:22px;">
            <h2 style="font-size:27px;">Welcome to your workspace ♡</h2>
            <p style="color:#887497;">
                Upload your documents. Ask questions. Discover answers.
            </p>
        </div>
        """, unsafe_allow_html=True)

        login_tab, register_tab = st.tabs([
            "♡ SIGN IN",
            "✿ CREATE ACCOUNT"
        ])

        with login_tab:

            with st.form("login_form"):

                st.markdown("### Welcome back")

                email = st.text_input(
                    "Email address",
                    placeholder="you@example.com"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password"
                )

                submitted = st.form_submit_button(
                    "Sign in to Lumi AI →",
                    type="primary",
                    use_container_width=True
                )

            if submitted:

                if not email.strip() or not password:
                    st.warning("Please enter your email and password.")

                else:
                    with st.spinner("Signing you in..."):

                        try:
                            response = api.login(
                                email.strip(),
                                password
                            )

                            if response.status_code == 200:

                                token = response.json()["access_token"]

                                st.session_state.token = token
                                st.session_state.email = email.strip()

                                api.set_token(token)
                                st.session_state.active_tab = "Chat"

                                st.rerun()

                            else:
                                st.error(
                                    response.json().get(
                                        "detail",
                                        "Login failed. Check your credentials."
                                    )
                                )

                        except Exception as exc:
                            st.error(f"Could not connect to backend: {exc}")

        with register_tab:

            with st.form("register_form"):

                st.markdown("### Create your account")

                new_email = st.text_input(
                    "Email address",
                    placeholder="you@example.com",
                    key="register_email"
                )

                new_password = st.text_input(
                    "Create password",
                    type="password",
                    placeholder="At least 8 characters",
                    key="register_password"
                )

                confirm_password = st.text_input(
                    "Confirm password",
                    type="password",
                    placeholder="Enter password again"
                )

                submitted = st.form_submit_button(
                    "Create my account →",
                    type="primary",
                    use_container_width=True
                )

            if submitted:

                if not new_email.strip() or not new_password:
                    st.warning("Please complete all fields.")

                elif new_password != confirm_password:
                    st.error("Your passwords do not match.")

                elif len(new_password) < 8:
                    st.error("Password must contain at least 8 characters.")

                else:
                    with st.spinner("Creating your account..."):

                        try:
                            response = api.register(
                                new_email.strip(),
                                new_password
                            )

                            if response.status_code == 201:
                                st.success(
                                    "Account created successfully! Please sign in."
                                )
                            else:
                                st.error(
                                    response.json().get(
                                        "detail",
                                        "Registration failed."
                                    )
                                )

                        except Exception as exc:
                            st.error(f"Could not connect to backend: {exc}")

    st.markdown("""
    <div style="
        text-align:center;
        color:#a08eae;
        font-size:12px;
        padding-top:30px;
    ">
        Made for curious minds · Lumi AI
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# KNOWLEDGE BASE STATUS
# =========================================================

def get_documents():

    response = api.get_documents()

    if response.status_code != 200:
        st.error(
            response.json().get(
                "detail",
                "Could not retrieve documents."
            )
        )
        return None

    return response.json()


def show_knowledge_status(documents):

    indexed = sum(
        1 for doc in documents
        if doc.get("status") == "indexed"
    )

    processing = sum(
        1 for doc in documents
        if doc.get("status") in ["processing", "extracted"]
    )

    failed = sum(
        1 for doc in documents
        if doc.get("status") == "indexing_failed"
    )

    st.markdown("### Your knowledge base status")

    if indexed:
        st.success(
            f"✓ Knowledge base ready · {indexed} document(s) indexed"
        )
    elif processing:
        st.warning("Your documents are being processed.")
    elif failed and not indexed:
        st.error("Your documents could not be indexed. Check their status below.")
    elif not documents:
        st.info(
            "Your knowledge base is empty. Upload a document or add a website."
        )

    c1, c2, c3 = st.columns(3)
    c1.metric("Total documents", len(documents))
    c2.metric("Indexed", indexed)
    c3.metric("Processing / Failed", f"{processing} / {failed}")


# =========================================================
# DOCUMENT MANAGEMENT
# =========================================================

def show_documents():

    show_section_header(
        "Your knowledge base",
        "Upload documents or add website URLs to build your personal knowledge library."
    )

    documents = get_documents()

    if documents is not None:
        show_knowledge_status(documents)

    upload_tab, website_tab, library_tab = st.tabs([
        "＋ Upload files",
        "↗ Add website",
        "▤ My documents"
    ])

    with upload_tab:

        with st.container(border=True):

            st.markdown("### Add your documents")

            st.write(
                "Choose a document to upload and index it for future questions."
            )

            uploaded_file = st.file_uploader(
                "Choose a file",
                type=["pdf", "docx", "txt", "md", "csv", "xlsx"],
                key="document_upload"
            )

            if uploaded_file:

                st.caption(
                    f"Selected: {uploaded_file.name} · "
                    f"{uploaded_file.size / 1024:.1f} KB"
                )

                if st.button(
                    "Upload and index document →",
                    type="primary",
                    key="upload_document"
                ):

                    with st.spinner(
                        "Uploading, extracting text and creating embeddings..."
                    ):

                        try:
                            response = api.upload_document(uploaded_file)

                            if response.status_code == 201:

                                data = response.json()

                                if data.get("status") == "indexed":
                                    st.success(
                                        f"{data.get('filename', uploaded_file.name)} "
                                        "is uploaded and indexed successfully."
                                    )
                                else:
                                    st.warning(
                                        f"Upload completed. Current status: "
                                        f"{data.get('status', 'Unknown')}"
                                    )

                                st.rerun()

                            else:
                                st.error(
                                    response.json().get(
                                        "detail",
                                        "Document upload failed."
                                    )
                                )

                        except Exception as exc:
                            st.error(f"Upload failed: {exc}")

    with website_tab:

        with st.container(border=True):

            st.markdown("### Add a website")

            st.write(
                "Enter a publicly accessible webpage URL to add its content "
                "to your knowledge base."
            )

            with st.form("url_form"):

                url = st.text_input(
                    "Website URL",
                    placeholder="https://example.com"
                )

                submitted = st.form_submit_button(
                    "Fetch and index website →",
                    type="primary",
                    use_container_width=True
                )

            if submitted:

                if not url.strip():
                    st.warning("Please enter a website URL.")

                else:
                    with st.spinner("Extracting and indexing website..."):

                        try:
                            response = api.ingest_url(url.strip())

                            if response.status_code == 201:

                                data = response.json()

                                if data.get("status") == "indexed":
                                    st.success(
                                        f"Website indexed successfully: "
                                        f"{data.get('filename', url.strip())}"
                                    )
                                else:
                                    st.warning(
                                        f"Website saved. Index status: "
                                        f"{data.get('status', 'Unknown')}"
                                    )

                                st.rerun()

                            else:
                                st.error(
                                    response.json().get(
                                        "detail",
                                        "Website ingestion failed."
                                    )
                                )

                        except Exception as exc:
                            st.error(f"Website request failed: {exc}")

    with library_tab:

        st.markdown("### Your uploaded documents")

        documents = get_documents()

        if documents is not None:

            if not documents:
                st.info(
                    "Your knowledge base is empty. "
                    "Upload your first document to get started."
                )

            else:

                st.caption(f"{len(documents)} document(s) in your library")

                for document in documents:

                    with st.container(border=True):

                        col1, col2 = st.columns([5, 1])

                        with col1:

                            st.markdown(
                                f"**📄 {document['filename']}**"
                            )

                            status = document.get("status", "unknown")

                            st.caption(
                                f"Type: {document.get('file_type', 'Unknown')} · "
                                f"Status: {status} · ID: {document['id']}"
                            )

                            if status == "indexed":
                                st.success("Available in your knowledge base.")
                            elif status in ["processing", "extracted"]:
                                st.warning("Document is being processed.")
                            elif status == "indexing_failed":
                                st.error("Document indexing failed.")
                            else:
                                st.info(f"Document status: {status}")

                        with col2:

                            if st.button(
                                "Delete",
                                key=f"delete_doc_{document['id']}"
                            ):

                                try:
                                    delete_response = api.delete_document(
                                        document["id"]
                                    )

                                    if delete_response.status_code == 200:
                                        st.success("Document deleted.")
                                        st.rerun()
                                    else:
                                        st.error(
                                            delete_response.json().get(
                                                "detail",
                                                "Delete failed."
                                            )
                                        )

                                except Exception as exc:
                                    st.error(str(exc))


# =========================================================
# CHAT INTERFACE
# =========================================================

def show_chat():

    show_section_header(
        "Chat with your knowledge base",
        "Ask questions and get answers from your uploaded documents."
    )

    documents = get_documents()

    indexed_count = 0

    if documents is not None:
        indexed_count = sum(
            1 for doc in documents
            if doc.get("status") == "indexed"
        )

        if indexed_count:
            st.success(
                f"✧ {indexed_count} document(s) are available to answer your questions."
            )
        else:
            st.warning(
                "No indexed documents yet. Upload and index a document first."
            )

    conversation_id = st.session_state.conversation_id

    if conversation_id is not None:

        try:
            response = api.get_messages(conversation_id)

            if response.status_code == 200:

                messages = response.json()

                for message in messages:

                    role = (
                        "assistant"
                        if message["role"] == "assistant"
                        else "user"
                    )

                    with st.chat_message(role):
                        st.markdown(message["content"])

            else:
                st.error(
                    response.json().get(
                        "detail",
                        "Could not load conversation."
                    )
                )

        except Exception as exc:
            st.error(f"Could not load conversation: {exc}")

    else:

        st.markdown("""
        <div style="
            background:linear-gradient(135deg,#f0e8ff,#fff0f7);
            border:1px solid #e6d8f2;
            border-radius:22px;
            padding:45px 25px;
            text-align:center;
            margin:20px 0 25px;
        ">
            <div style="font-size:42px;">✧</div>
            <h2 style="margin-top:10px;">What would you like to discover?</h2>
            <p style="color:#806d91;">
                Your documents are your knowledge source.
                Ask Lumi AI anything about their content.
            </p>
        </div>
        """, unsafe_allow_html=True)

    question = st.chat_input(
        "Ask a question about your documents..."
    )

    if question:

        if indexed_count == 0:
            st.warning(
                "Please upload and index at least one document before chatting."
            )
        else:

            with st.spinner(
                "Searching your documents and generating an answer..."
            ):

                try:
                    response = api.chat(
                        question,
                        conversation_id
                    )

                    if response.status_code == 200:

                        data = response.json()

                        st.session_state.conversation_id = data["conversation_id"]

                        st.rerun()

                    else:
                        st.error(
                            response.json().get(
                                "detail",
                                "Could not generate an answer."
                            )
                        )

                except Exception as exc:
                    st.error(f"Chat request failed: {exc}")


# =========================================================
# SIDEBAR AND DASHBOARD
# =========================================================

def show_dashboard():

    with st.sidebar:

        st.markdown("""
        <div style="padding:5px 0 15px;">
            <div style="
                font-size:30px;
                font-weight:800;
                color:#7548ad;
            ">✿ Lumi AI</div>
            <div style="
                color:#887497;
                font-size:11px;
                letter-spacing:1px;
            ">DOCUMENT INTELLIGENCE</div>
        </div>
        """, unsafe_allow_html=True)

        st.caption(f"Signed in as {st.session_state.email}")

        if st.button(
            "＋ New conversation",
            type="primary",
            use_container_width=True
        ):
            st.session_state.conversation_id = None
            st.session_state.active_tab = "Chat"
            st.rerun()

        st.divider()

        st.markdown("### Recent conversations")

        try:

            response = api.get_conversations()

            if response.status_code == 200:

                conversations = response.json()

                if not conversations:
                    st.caption("No conversations yet.")

                for conversation in conversations:

                    col1, col2 = st.columns([5, 1])

                    with col1:

                        if st.button(
                            conversation["title"],
                            key=f"conversation_{conversation['id']}",
                            use_container_width=True
                        ):
                            st.session_state.conversation_id = conversation["id"]
                            st.session_state.active_tab = "Chat"
                            st.rerun()

                    with col2:

                        if st.button(
                            "✕",
                            key=f"delete_conversation_{conversation['id']}"
                        ):

                            delete_response = api.delete_conversation(
                                conversation["id"]
                            )

                            if delete_response.status_code == 200:

                                if (
                                    st.session_state.conversation_id
                                    == conversation["id"]
                                ):
                                    st.session_state.conversation_id = None

                                st.rerun()

                            else:
                                st.error("Could not delete conversation.")

            else:
                st.caption("Could not load conversation history.")

        except Exception:
            st.caption("Unable to connect to conversation history.")

        st.divider()

        st.markdown("### Workspace")

        if st.button(
            "📁 Knowledge base",
            use_container_width=True
        ):
            st.session_state.active_tab = "Knowledge Base"
            st.rerun()

        if st.button(
            "💬 Chat workspace",
            use_container_width=True
        ):
            st.session_state.active_tab = "Chat"
            st.rerun()

        st.divider()

        if st.button("Log out", use_container_width=True):

            st.session_state.token = None
            st.session_state.email = None
            st.session_state.conversation_id = None
            st.session_state.active_tab = "Chat"

            api.set_token(None)

            st.rerun()

    # MAIN WORKSPACE

    st.markdown("""
    <div style="margin-bottom:15px;">
        <div style="
            color:#997eac;
            font-size:12px;
            letter-spacing:1.5px;
            font-weight:700;
        ">YOUR PERSONAL AI WORKSPACE</div>
        <h1 style="margin:5px 0;">Welcome to Lumi AI ✨</h1>
        <p style="color:#887497;">
            Your documents. Your knowledge. One intelligent workspace.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Live knowledge base overview

    documents = get_documents()

    if documents is not None:
        show_knowledge_status(documents)

    st.divider()

    active_tab = st.session_state.active_tab

    if active_tab == "Chat":
        show_chat()
    else:
        show_documents()


# =========================================================
# APPLICATION ROUTING
# =========================================================

if not st.session_state.token:

    show_authentication()

else:

    api.set_token(st.session_state.token)
    show_dashboard()
