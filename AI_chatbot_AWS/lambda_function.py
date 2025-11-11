import sys, os, json, boto3, httpx
sys.path.append("/opt/python/lib/python3.12/site-packages")
sys.path.append("/opt/python")

from openai import OpenAI


def get_secret(secret_name):
    sm_client = boto3.client("secretsmanager")
    response = sm_client.get_secret_value(SecretId=secret_name)
    secret_dict = json.loads(response["SecretString"])
    return secret_dict["OPENAI_API_KEY"]


def lambda_handler(event, context):
    try:
        # Parse the incoming body (from API Gateway or test)
        body = json.loads(event.get("body", "{}"))
        user_message = body.get("message", "I am so excited to learn devops")

        # Fetch the OpenAI API key from AWS Secrets Manager
        api_key = get_secret("open_ai_secret")

        # Initialize OpenAI client (no proxy issues)
        client = OpenAI(api_key=api_key, http_client=httpx.Client())

        # Send to GPT-4.1-nano
        completion = client.chat.completions.create(
            model="gpt-4.1-nano",
            messages=[{"role": "user", "content": user_message}]
        )

        # Extract text reply
        reply = completion.choices[0].message.content

        return {
            "statusCode": 200,
            "body": json.dumps({"reply": reply})
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
