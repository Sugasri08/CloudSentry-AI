import os
from dotenv import load_dotenv
load_dotenv(override=True)

import streamlit as st
from langchain_core.messages import HumanMessage
from agent.graph import agent
from storage.history import save_incident, recent_incidents

st.set_page_config(page_title="CloudSentry AI",page_icon="☁️",layout="wide")
st.title("☁️ CloudSentry AI")
st.caption("Agentic AWS incident investigation • CloudWatch + LangGraph + Groq")

with st.sidebar:
    st.subheader("Configuration")
    st.write("AWS Region:",os.getenv("AWS_REGION","ap-south-1"))
    st.write("Log group:",os.getenv("CLOUDWATCH_LOG_GROUP","/aws/lambda/cloudsentry-demo-api"))
    st.info("Read-only investigation. CloudSentry recommends actions but does not modify AWS.")

incident = st.text_area("Describe the incident",
    placeholder="Users are receiving HTTP 500 errors and database connection timeouts.",
    height=130)
lookback = st.selectbox("CloudWatch lookback window (minutes)",[15,30,60,120,360,720],index=3)

if st.button("Investigate incident",type="primary",disabled=not incident.strip()):
    prompt = (f"Investigate this incident: {incident}\n"
              f"Inspect CloudWatch logs from the last {lookback} minutes. "
              "Use the tools needed and base conclusions on returned evidence.")
    with st.spinner("CloudSentry is investigating AWS logs..."):
        try:
            result = agent.invoke({"messages":[HumanMessage(content=prompt)]})
            final = next((m for m in reversed(result["messages"]) if m.type=="ai" and m.content),None)
            report = final.content if final else "The agent did not return a final report."
            st.markdown(report)
            save_incident(incident,str(report))
            st.success("Investigation saved to local SQLite history.")
        except Exception as exc:
            st.error(f"Investigation failed: {exc}")

st.divider()
st.subheader("Previous investigations")
for item in recent_incidents(10):
    with st.expander(f"{item['created_at']} — {item['incident'][:90]}"):
        st.write(item["diagnosis"])
