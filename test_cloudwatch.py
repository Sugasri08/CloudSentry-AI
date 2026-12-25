from dotenv import load_dotenv
load_dotenv(override=True)
from aws.cloudwatch_service import fetch_recent_logs

try:
    logs = fetch_recent_logs(minutes=120)
    print("AWS CLOUDWATCH CONNECTION SUCCESSFUL")
    print("Events found:",len(logs))
    for item in logs:
        print(item["message"])
except Exception as exc:
    print("AWS CLOUDWATCH CONNECTION FAILED")
    print(exc)
