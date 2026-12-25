# CloudSentry AI

Agentic AWS incident investigation using LangGraph, Groq, CloudWatch Logs, and SQLite history.

## Setup
1. Activate your Python virtual environment.
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your Groq key.
4. Configure AWS CLI with your restricted IAM identity: `aws configure`
5. Confirm the Lambda log group exists and IAM allows `logs:FilterLogEvents`.
6. `python test_cloudwatch.py`
7. `streamlit run app.py`

This version reads a real CloudWatch log group. SQLite stores previous investigations locally.
It does not create AWS resources, modify infrastructure, or execute remediation.
AWS usage may incur charges; check your account's Free Tier and Billing dashboard.
