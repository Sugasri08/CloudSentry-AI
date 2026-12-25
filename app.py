
import os
import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage

load_dotenv(override=False)

for key in [
    "GROQ_API_KEY",
    "AWS_ACCESS_KEY_ID",
    "AWS_SECRET_ACCESS_KEY",
    "AWS_DEFAULT_REGION",
    "AWS_REGION",
    "LAMBDA_FUNCTION_NAME",
    "CLOUDWATCH_LOG_GROUP"
]:
    try:
        value = st.secrets.get(key)
        if value:
            os.environ[key] = str(value)
    except Exception:
        pass

from agent.graph import agent
from aws.cloudwatch_service import fetch_lambda_metrics
from storage.history import save_incident, recent_incidents

load_dotenv(override=True)

REGION = os.getenv("AWS_REGION", "ap-south-1")
LOG_GROUP = os.getenv(
    "CLOUDWATCH_LOG_GROUP",
    "/aws/lambda/cloudsentry-demo-api"
)
FUNCTION = os.getenv(
    "LAMBDA_FUNCTION_NAME",
    "cloudsentry-demo-api"
)

st.set_page_config(
    page_title="CloudSentry AI | Cloud Operations",
    page_icon="☁️",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #0b1220;
    color: #e5edf8;
}
.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}
[data-testid="stSidebar"] {
    background: #111c2e;
    border-right: 1px solid #26364d;
}
.hero {
    background: linear-gradient(120deg, #142b47, #102039);
    border: 1px solid #294564;
    padding: 26px;
    border-radius: 16px;
    margin-bottom: 22px;
}
.hero h1 {
    color: #f4f8ff;
    font-size: 34px;
    margin-bottom: 5px;
}
.hero p {
    color: #a9bdd4;
    margin: 0;
}
.eyebrow {
    color: #65c7f7;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
}
.metric-card {
    background: #121f32;
    border: 1px solid #263b55;
    border-radius: 13px;
    padding: 18px;
    min-height: 112px;
}
.metric-label {
    color: #9bb0c9;
    font-size: 13px;
}
.metric-value {
    color: #f3f7ff;
    font-size: 27px;
    font-weight: 700;
    margin-top: 8px;
}
.section-label {
    color: #69c9f5;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.5px;
}
div.stButton > button[kind="primary"] {
    background: #1677b8;
    border: none;
    color: white;
    border-radius: 9px;
    font-weight: 600;
}
div.stButton > button[kind="primary"]:hover {
    background: #2196d2;
    color: white;
}
div[data-testid="stTextArea"] textarea {
    background: #111f33;
    color: #edf5ff;
    border: 1px solid #344b68;
    border-radius: 10px;
}
hr {
    border-color: #263b55;
}
</style>
""", unsafe_allow_html=True)


def metric_value(data, name):
    points = data.get("metrics", {}).get(name, [])

    if not points:
        return "—"

    values = [float(point["value"]) for point in points]

    if name == "Duration":
        return f"{sum(values) / len(values):,.0f} ms"

    return f"{sum(values):,.0f}"


def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


with st.sidebar:
    st.markdown("## ☁️ CloudSentry AI")
    st.caption("AI-powered cloud incident intelligence")
    st.divider()

    st.markdown("### AWS Configuration")
    st.write(f"**Region:** `{REGION}`")
    st.write(f"**Lambda:** `{FUNCTION}`")
    st.write(f"**Log group:** `{LOG_GROUP}`")

    st.divider()
    st.markdown("### System capabilities")
    st.success("CloudWatch Logs integration")
    st.success("CloudWatch Metrics retrieval")
    st.success("LangGraph investigation agent")
    st.success("SQLite incident history")

    st.info(
        "Read-only monitoring. CloudSentry recommends actions "
        "but never modifies AWS infrastructure."
    )

    st.caption("CloudSentry AI · Portfolio prototype")


st.markdown("""
<div class="hero">
    <div class="eyebrow">CLOUD OPERATIONS / INCIDENT INTELLIGENCE</div>
    <h1>CloudSentry AI</h1>
    <p>Investigate cloud incidents with AWS evidence and agentic AI.</p>
</div>
""", unsafe_allow_html=True)


top_left, top_right = st.columns([3, 1])

with top_left:
    st.markdown("### Infrastructure overview")
    st.caption(
        f"Monitoring {FUNCTION} · {REGION}"
    )

with top_right:
    if st.button("↻ Refresh metrics", use_container_width=True):
        with st.spinner("Fetching CloudWatch metrics..."):
            try:
                st.session_state["cloud_metrics"] = (
                    fetch_lambda_metrics(minutes=60)
                )
                st.session_state["metrics_error"] = None
            except Exception as exc:
                st.session_state["metrics_error"] = str(exc)

metrics = st.session_state.get("cloud_metrics")
metrics_error = st.session_state.get("metrics_error")

if metrics_error:
    st.warning(f"Metrics unavailable: {metrics_error}")

if metrics:
    st.caption(
        f"CloudWatch metrics · Last {metrics['window_minutes']} minutes"
    )
else:
    st.caption("Refresh metrics to retrieve the latest CloudWatch datapoints.")

m1, m2, m3, m4 = st.columns(4)

with m1:
    metric_card(
        "INVOCATIONS",
        metric_value(metrics, "Invocations") if metrics else "—"
    )

with m2:
    metric_card(
        "ERRORS",
        metric_value(metrics, "Errors") if metrics else "—"
    )

with m3:
    metric_card(
        "AVG DURATION",
        metric_value(metrics, "Duration") if metrics else "—"
    )

with m4:
    metric_card(
        "THROTTLES",
        metric_value(metrics, "Throttles") if metrics else "—"
    )

st.write("")
st.divider()

left, right = st.columns([1.5, 1], gap="large")

with left:
    st.markdown(
        '<div class="section-label">01 / INCIDENT INVESTIGATION</div>',
        unsafe_allow_html=True
    )
    st.subheader("Investigate an incident")
    st.caption(
        "Describe the problem. The agent will inspect available AWS evidence."
    )

    incident = st.text_area(
        "Incident description",
        placeholder=(
            "Example: Users are receiving HTTP 500 errors "
            "and database connection timeouts."
        ),
        height=145,
        label_visibility="collapsed"
    )

    lookback = st.selectbox(
        "Investigation time window",
        [15, 30, 60, 120, 360, 720],
        index=3,
        format_func=lambda x: f"Last {x} minutes"
    )

    investigate = st.button(
        "Run AI investigation →",
        type="primary",
        use_container_width=True,
        disabled=not incident.strip()
    )

    if investigate:
        prompt = (
            f"Investigate this incident: {incident}\n"
            f"Inspect CloudWatch logs from the last {lookback} minutes. "
            "Use available tools and distinguish observed evidence "
            "from hypotheses. Never invent AWS metrics or logs."
        )

        with st.spinner(
            "Analyzing incident evidence with CloudSentry AI..."
        ):
            try:
                result = agent.invoke({
                    "messages": [HumanMessage(content=prompt)]
                })

                final = next(
                    (
                        message
                        for message in reversed(result["messages"])
                        if message.type == "ai" and message.content
                    ),
                    None
                )

                report = (
                    final.content
                    if final
                    else "The agent did not return a final report."
                )

                st.session_state["latest_report"] = report
                st.session_state["latest_incident"] = incident

                save_incident(incident, str(report))
                st.success("Investigation saved successfully.")

            except Exception as exc:
                st.error(f"Investigation failed: {exc}")

with right:
    st.markdown(
        '<div class="section-label">02 / PLATFORM OVERVIEW</div>',
        unsafe_allow_html=True
    )
    st.subheader("Investigation workflow")

    st.markdown("""
    **01 · Collect**

    Retrieve real AWS CloudWatch log events.

    **02 · Analyze**

    Use the LangGraph agent to investigate evidence.

    **03 · Diagnose**

    Separate observed findings from possible causes.

    **04 · Recommend**

    Generate human-reviewed remediation suggestions.
    """)

    st.divider()
    st.markdown("**Safety controls**")
    st.caption("✓ Read-only AWS investigation")
    st.caption("✓ Evidence-based reporting")
    st.caption("✓ No automatic infrastructure changes")


if "latest_report" in st.session_state:
    st.divider()
    st.markdown(
        '<div class="section-label">03 / INVESTIGATION RESULTS</div>',
        unsafe_allow_html=True
    )
    st.subheader("Latest incident report")
    st.markdown(
        f"**Incident:** {st.session_state['latest_incident']}"
    )

    with st.container(border=True):
        st.markdown(st.session_state["latest_report"])


st.divider()

st.markdown(
    '<div class="section-label">04 / INCIDENT HISTORY</div>',
    unsafe_allow_html=True
)
st.subheader("Previous investigations")

history = recent_incidents(10)

if history:
    for item in history:
        with st.expander(
            f"{item['created_at']} · {item['incident'][:85]}"
        ):
            st.write(item["diagnosis"])
else:
    st.caption("No previous investigations recorded yet.")

st.divider()
st.caption(
    "CloudSentry AI · Built with AWS CloudWatch, Python, "
    "LangGraph, Groq and Streamlit"
)
