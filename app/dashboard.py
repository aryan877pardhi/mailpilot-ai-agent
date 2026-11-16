import sys
from pathlib import Path

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.database.email_repository import (
    save_email,
    save_analysis,
    save_agent_log,
    save_approval,
    claim_send,
    mark_send_success,
    mark_send_failure,
    get_agent_logs,
)
# --------------------------------------------------
# Project path
# --------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

import os
from dotenv import load_dotenv

load_dotenv()

DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"

from app.services.gmail_service import fetch_emails, send_reply
from app.services.demo_data import fetch_demo_emails
from app.agents.multi_agent_graph import run_multi_agent_system


# --------------------------------------------------
# Page configuration
# --------------------------------------------------
st.set_page_config(
    page_title="MailPilot | AI Email Agent",
    page_icon="ðŸ“¨",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# Custom styling
# --------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: #080d18;
        color: #e8edf7;
    }

    [data-testid="stSidebar"] {
        background: #0d1424;
        border-right: 1px solid #1d2a40;
    }

    .main-title {
        font-size: 34px;
        font-weight: 800;
        color: #f1f5ff;
        margin-bottom: 2px;
    }

    .subtitle {
        color: #8998b2;
        font-size: 14px;
        margin-bottom: 25px;
    }

    .panel {
        background: #111b2d;
        border: 1px solid #263650;
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 14px;
    }

    .panel-title {
        font-size: 17px;
        font-weight: 700;
        color: #eaf0ff;
        margin-bottom: 12px;
    }

    .muted {
        color: #8998b2;
        font-size: 12px;
    }

    .status-text {
        color: #9aabc5;
        font-size: 13px;
    }

    div[data-testid="stMetric"] {
        background: #111b2d;
        border: 1px solid #263650;
        padding: 15px;
        border-radius: 12px;
    }

    div[data-testid="stMetricLabel"] {
        color: #9aabc5;
    }

    div[data-testid="stMetricValue"] {
        color: #f1f5ff;
    }

    .stButton > button {
        border-radius: 9px;
        font-weight: 600;
        min-height: 42px;
    }

    .stTextInput input, .stTextArea textarea {
        background: #0d1728;
        color: #e8edf7;
        border: 1px solid #2b3b56;
        border-radius: 8px;
    }

    hr {
        border-color: #263650;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# Session state
# --------------------------------------------------
defaults = {
    "analysis": None,
    "reply": "",
    "status": "Waiting for review",
    "route": "",
    "agent_result": None,
    "error": "",
    "gmail_emails": [],
    "selected_email_index": 0,
    "reply_version": 0,
    "subject_input": "Damaged laptop refund request",
    "selected_email": None,
"sent_message_ids": [],
    "body_input": """Hi, my name is Rahul Sharma.

My order ID is ORD12345.

I received a damaged laptop and want a refund.
Please help me.""",
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset_analysis():
    """Clear previous analysis and approval state."""
    st.session_state.analysis = None
    st.session_state.reply = ""
    st.session_state.status = "Waiting for review"
    st.session_state.route = ""
    st.session_state.agent_result = None
    st.session_state.error = ""
    st.session_state.reply_version += 1


def load_selected_email():
    emails = st.session_state.gmail_emails
    index = st.session_state.selected_email_index

    if emails and 0 <= index < len(emails):
        email = emails[index]

        st.session_state.selected_email = email
        st.session_state.subject_input = email.get("subject", "")
        st.session_state.body_input = email.get("body", "")
        st.session_state.selected_email = emails[0]

        reset_analysis()


# --------------------------------------------------
# Sidebar
# --------------------------------------------------
with st.sidebar:
    st.markdown("## ðŸ“¨ MailPilot")
    st.caption("Autonomous AI Customer Email Agent")

    st.divider()

    st.markdown("### WORKSPACE")

    st.markdown("ðŸ“¥ Email Processing")
    st.markdown("ðŸ¤– AI Agent System")
    st.markdown("ðŸ§  Intelligence & Analysis")
    st.markdown("âœ… Human Approval")

    st.divider()

    st.markdown("### SYSTEM STATUS")

    st.markdown(
        """
        <p class="status-text">â— Groq AI integration configured</p>
        <p class="status-text">â— Gmail integration available</p>
        <p class="status-text">â— Human approval required</p>
        <p class="status-text">â— Multi-agent workflow</p>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    st.caption("MailPilot | AI Agent Project")
    st.caption("Human-in-the-loop email automation")


# --------------------------------------------------
# Header
# --------------------------------------------------
st.markdown(
    '<div class="main-title">MailPilot Dashboard</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="subtitle">Intelligent email processing powered by multiple AI agents.</div>',
    unsafe_allow_html=True,
)


# --------------------------------------------------
# Dashboard metrics
# --------------------------------------------------
col1, col2, col3, col4 = st.columns(4)

col1.metric("AI ENGINE", "Groq")
col2.metric("WORKFLOW", "LangGraph")
col3.metric("EMAIL SOURCE", "Gmail")
col4.metric("APPROVAL", "Human-in-loop")


st.divider()


# --------------------------------------------------
# Email integration
# --------------------------------------------------

if DEMO_MODE:
    st.markdown("### ðŸ§ª MailPilot Demo Inbox")
else:
    st.markdown("### ðŸ“¥ Gmail Test Inbox")

gmail_col1, gmail_col2 = st.columns([1, 3])

with gmail_col1:
    button_label = (
        "Load Demo Emails" if DEMO_MODE
        else "Fetch Test Emails"
    )

    if st.button(button_label, use_container_width=True):
        try:
            if DEMO_MODE:
                with st.spinner("Loading sample customer emails..."):
                    emails = fetch_demo_emails()
            else:
                with st.spinner("Fetching emails from Gmail..."):
                    emails = fetch_emails(
                        max_results=20,
                        label_name="Mailpilot-test",
                    )

            for email in emails:
                save_email(email)

            st.session_state.gmail_emails = emails
            st.session_state.selected_email_index = 0

            if emails:
                st.session_state.selected_email = emails[0]
                st.session_state.subject_input = emails[0].get("subject", "")
                st.session_state.body_input = emails[0].get("body", "")

                reset_analysis()

                st.success(f"Loaded {len(emails)} email(s).")
            else:
                st.info("No emails available.")

        except Exception as e:
            st.error(f"Email loading error: {e}")

with gmail_col2:
    if DEMO_MODE:
        st.caption(
            "Demo mode: fictional sample emails only. "
            "No Gmail account is accessed."
        )
    else:
        st.caption(
            "Only emails with the Gmail label 'Mailpilot-test' are fetched."
        )



# --------------------------------------------------
# Email selection
# --------------------------------------------------
if st.session_state.gmail_emails:

    emails = st.session_state.gmail_emails

    st.selectbox(
        "Select an email",
        options=list(range(len(emails))),
        format_func=lambda i: (
            f"{emails[i].get('subject', 'No subject')} "
            f"â€” {emails[i].get('sender', 'Unknown sender')}"
        ),
        key="selected_email_index",
        on_change=load_selected_email,
    )


st.divider()


# --------------------------------------------------
# Email input section
# --------------------------------------------------
st.markdown("### âœ‰ï¸ Email Workspace")

left, right = st.columns([1.1, 0.9], gap="large")

with left:
    st.markdown("#### Customer Email")

    subject = st.text_input(
        "Email Subject",
        key="subject_input",
    )

    body = st.text_area(
        "Email Message",
        height=250,
        key="body_input",
    )

    analyze_clicked = st.button(
        "âœ¨ Analyze with AI Agents",
        type="primary",
        use_container_width=True,
    )


# --------------------------------------------------
# Multi-agent processing
# --------------------------------------------------

if analyze_clicked:

    emails = st.session_state.get("gmail_emails", [])
    index = st.session_state.get("selected_email_index", 0)

    # Recover the selected original Gmail email
    if emails and 0 <= index < len(emails):
        st.session_state.selected_email = emails[index]

    if not subject.strip() or not body.strip():
        st.error("Please enter an email subject and message.")

    elif not st.session_state.selected_email:
        st.error("No Gmail email found. Click Fetch Test Emails first.")

    else:
        try:
            with st.spinner("MailPilot agents are analyzing..."):

                email_id = save_email(st.session_state.selected_email)

                result = run_multi_agent_system(
                  subject=subject,
                  body=body,
                  email_id=email_id
)


            st.session_state.analysis = result.get("analysis")
            st.session_state.reply = result.get("customer_reply", "")
            st.session_state.route = result.get("route", "human_review")
            st.session_state.agent_result = result.get("agent_result")
            st.session_state.status = result.get("status", "unknown")
            st.session_state.error = result.get("error", "")
            st.session_state.reply_version += 1

            st.success("AI processing completed.")

        except Exception as e:
            st.error(f"AI processing failed: {e}")
            # Save AI analysis to PostgreSQL
        # Save AI analysis to PostgreSQL
        emails = st.session_state.get("gmail_emails", [])
        index = st.session_state.get("selected_email_index", 0)

        if emails and 0 <= index < len(emails):
            selected_email = emails[index]

            email_id = save_email(selected_email)

    # Save analysis
            save_analysis(
        email_id,
        result["analysis"]
    )

    # Save agent execution log
            save_agent_log(
        email_id=email_id,
        agent_name=result["route"],
        status="completed",
        output_summary=str(result["agent_result"])
    )



# --------------------------------------------------
# AI Intelligence panel
# --------------------------------------------------
with right:

    st.markdown("#### ðŸ§  AI Intelligence")

    analysis = st.session_state.analysis

    if isinstance(analysis, dict):

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric(
            "EMAIL TYPE",
            analysis.get("email_type", "Unknown")
            .replace("_", " ")
            .title(),
        )

        metric2.metric(
            "INTENT",
            analysis.get("intent", "Unknown")
            .replace("_", " ")
            .title(),
        )

        metric3.metric(
            "PRIORITY",
            analysis.get("priority", "Unknown").upper(),
        )

        st.markdown("**Extracted Customer Information**")

        st.markdown("Customer Name")
        st.write(analysis.get("customer_name") or "Unknown")

        st.markdown("Order ID")
        st.write(analysis.get("order_id") or "Not provided")

        st.markdown("Issue Summary")
        st.write(
            analysis.get("issue_summary", "Not available")
        )

        st.markdown("Recommended Action")
        st.write(
            analysis.get("required_action", "Manual review")
        )

        st.divider()

        st.markdown("**Selected AI Agent**")
        st.info(
            st.session_state.route.replace("_", " ").title()
            if st.session_state.route
            else "Not selected"
        )

        st.markdown("**Workflow Status**")
        st.write(st.session_state.status)

    else:
        st.info(
            "Email analysis will appear here after you run the AI workflow."
        )

        if st.session_state.status == "waiting_for_human_review":
            st.warning("Human review is required.")

        if st.session_state.error:
            st.error(st.session_state.error)


# --------------------------------------------------
# Agent Execution History - Grouped by Workflow Run
# --------------------------------------------------

st.divider()
st.markdown("### ðŸ¤– Agent Execution History")

selected_email = st.session_state.get("selected_email")

if selected_email and selected_email.get("id"):

    try:
        email_id = save_email(selected_email)
        logs = get_agent_logs(email_id=email_id, limit=200)

        if logs:

            # Group logs by workflow run ID
            workflow_groups = {}

            for log in logs:
                run_id = log.get("workflow_run_id") or "legacy"

                if run_id not in workflow_groups:
                    workflow_groups[run_id] = []

                workflow_groups[run_id].append(log)

            st.caption(
                f"{len(logs)} agent executions across "
                f"{len(workflow_groups)} workflow runs"
            )

            # Overall statistics
            completed = sum(
                1 for log in logs
                if log["status"] == "completed"
            )

            failed = sum(
                1 for log in logs
                if log["status"] == "failed"
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Executions", len(logs))
            col2.metric("Completed", completed)
            col3.metric("Failed", failed)

            st.divider()

            # Display newest workflow runs first
            for run_id, run_logs in workflow_groups.items():

                run_completed = sum(
                    1 for log in run_logs
                    if log["status"] == "completed"
                )

                run_failed = sum(
                    1 for log in run_logs
                    if log["status"] == "failed"
                )

                run_status = (
                    "Failed" if run_failed > 0
                    else "Completed"
                )

                run_title = (
                    "Legacy Logs (No Workflow ID)"
                    if run_id == "legacy"
                    else f"Workflow Run â€” {run_status}"
                )

                with st.expander(
                    f"ðŸ”„ {run_title} | "
                    f"{len(run_logs)} agent executions",
                    expanded=False
                ):

                    if run_id != "legacy":
                        st.markdown("**Workflow Run ID**")
                        st.code(run_id)

                    col1, col2, col3 = st.columns(3)

                    col1.metric("Agents", len(run_logs))
                    col2.metric("Completed", run_completed)
                    col3.metric("Failed", run_failed)

                    st.markdown("#### Agent Details")

                    for log in run_logs:

                        agent_name = (
                            log["agent_name"]
                            .replace("_", " ")
                            .title()
                        )

                        status = log["status"] or "unknown"

                        st.markdown(
                            f"**{agent_name}** â€” {status.upper()}"
                        )

                        st.caption(
                            f"Execution ID: {log['id']} | "
                            f"Time: {log['created_at']}"
                        )

                        if log["output_summary"]:
                            st.write(log["output_summary"])

                        if log["error_message"]:
                            st.error(log["error_message"])

                        st.divider()

        else:
            st.info(
                "No agent execution history found. "
                "Run AI analysis to generate records."
            )

    except Exception as e:
        st.error(f"Could not load agent history: {e}")

else:
    st.info("Fetch and select a Gmail test email first.")



# --------------------------------------------------
# Generated response and human approval
# --------------------------------------------------

# --------------------------------------------------
# Generated Response and Human Approval
# --------------------------------------------------

st.divider()
st.markdown("### ðŸ’¬ Response & Human Approval")

if st.session_state.reply:

    edited_reply = st.text_area(
        "Review and edit the AI-generated reply:",
        value=st.session_state.reply,
        height=250,
        key=f"reply_editor_{st.session_state.reply_version}",
    )

    st.markdown(f"**Current status:** {st.session_state.status}")

    approve_col, reject_col = st.columns(2)

    with approve_col:
        if st.button(
            "âœ… Approve & Send",
            type="primary",
            use_container_width=True,
            disabled=st.session_state.status in (
                "Sent",
                "Send result uncertain â€” manual check required",
                "Rejected",
            ),
        ):

            emails = st.session_state.get("gmail_emails", [])
            index = st.session_state.get("selected_email_index", 0)

            original_email = None

            if emails and 0 <= index < len(emails):
                original_email = emails[index]

            if not original_email:
                st.error("No original Gmail email selected.")

            elif not edited_reply.strip():
                st.error("Reply cannot be empty.")


            else:
                try:
                    email_id = save_email(original_email)

                    # Record human approval in PostgreSQL
                    save_approval(
                        email_id=email_id,
                        decision="approved",
                        edited_reply=edited_reply,
                    )

                    st.session_state.reply = edited_reply

                    if DEMO_MODE:
                        # Never connect to Gmail or send an email in demo mode
                        st.session_state.status = "Approved (Demo)"
                        from app.database.database import SessionLocal
                        from app.database.models import Email

                        db = SessionLocal()
                        try:
                            email_record = db.query(Email).filter_by(id=email_id).first()

                            if email_record:
                             email_record.processing_status = "approved_demo"
                             db.commit()
                        finally:
                            db.close()

                        st.success(
                            "Demo approval recorded successfully! "
                            "No real email was sent."
                        )

                    else:
                        # Reserve the email before attempting a real Gmail send
                        claim_send(
                            email_id=email_id,
                            original_gmail_message_id=original_email["id"],
                            gmail_thread_id=original_email["thread_id"],
                            recipient=original_email["sender"],
                            subject=original_email["subject"],
                        )

                        try:
                            result = send_reply(
                                original_email=original_email,
                                reply_body=edited_reply,
                            )

                        except Exception as send_error:
                            try:
                                mark_send_failure(
                                    original_gmail_message_id=original_email["id"],
                                    error_message=str(send_error),
                                    uncertain=True,
                                )
                            except Exception as db_error:
                                st.error(
                                    f"Could not record send result. "
                                    f"Check Gmail Sent and PostgreSQL manually: {db_error}"
                                )

                            st.session_state.status = (
                                "Send result uncertain â€” manual check required"
                            )

                            st.error(
                                "Delivery could not be confirmed. "
                                "Check Gmail Sent before attempting another send."
                            )

                        else:
                            mark_send_success(
                                original_gmail_message_id=original_email["id"],
                                gmail_sent_message_id=result["message_id"],
                            )

                            st.session_state.status = "Sent"

                            st.success(
                                f"Reply successfully sent to {result['recipient']}!"
                            )

                except Exception as e:
                    st.error(f"Approval or sending process failed: {e}")


    with reject_col:
        if st.button(
            "âŒ Reject Reply",
            use_container_width=True,
            disabled=st.session_state.status in (
                "Sent",
                "Approved (DEMO)",
                "Send result uncertain â€” manual check required",
                "Rejected",
            ),
        ):
            emails = st.session_state.get("gmail_emails", [])
            index = st.session_state.get("selected_email_index", 0)

            if emails and 0 <= index < len(emails):
                email_id = save_email(emails[index])

                save_approval(
                    email_id=email_id,
                    decision="rejected",
                    edited_reply="",
                )

            st.session_state.reply = ""
            st.session_state.status = "Rejected"
            st.session_state.reply_version += 1

            st.warning("Generated reply rejected.")

elif st.session_state.status == "waiting_for_human_review":

    st.warning(
        "The AI workflow could not generate a reply automatically. "
        "Please review the email manually."
    )

elif st.session_state.status == "response_generation_failed_needs_review":

    st.error(
        "Reply generation failed. Please review the email manually."
    )

elif st.session_state.status == "Sent":

    st.success("This reply has already been sent.")

else:

    st.info(
        "Your generated customer response will appear here after analysis."
    )



# --------------------------------------------------
# Footer
# --------------------------------------------------

st.divider()

st.caption(
    "MailPilot | AI-powered email processing | "
    "All customer replies require human approval."
)
