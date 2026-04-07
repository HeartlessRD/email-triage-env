import argparse
import json
import os
import sys
from pathlib import Path
from openai import OpenAI

ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR / "module-6"))

from models import EmailAction
from client import EmailTriageEnv
from grades import grade_task_easy, grade_task_medium, grade_task_hard


API_BASE_URL = os.getenv("API_BASE_URL", "<your-active-base-url>")
MODEL_NAME = os.getenv("MODEL_NAME", "<your-active-model>")
HF_TOKEN = os.getenv("HF_TOKEN")
LOCAL_IMAGE_NAME = os.getenv("LOCAL_IMAGE_NAME")  # Optional when using from_docker_image()
OPENENV_BASE_URL = os.getenv("OPENENV_BASE_URL", "http://localhost:7860")

client_kwargs = {"base_url": API_BASE_URL}
if HF_TOKEN is not None:
    client_kwargs["api_key"] = HF_TOKEN

openai_client = OpenAI(**client_kwargs)


def gpt_policy(observation) -> EmailAction:
    """Use GPT-4 to decide the action based on the email observation."""
    prompt = f"""
You are an AI assistant helping with email triage. Analyze the following email and decide on the best action.

Email Subject: {observation.subject}
Email Body: {observation.body}
Customer Tier: {observation.customer_tier}
Features: {observation.features}
Task Stage: {observation.task_stage}
History: {observation.history}

Available actions:
- classify: Categorize the email with label, urgency, and team
- route: Assign to a team
- reply: Send a response
- close: Mark as resolved

For classify action, choose from:
Labels: payment_issue, software_crash, query, bug, feature_request, account_issue, refund_request
Urgency: low, medium, high
Teams: billing, engineering, support

Respond with a JSON object like:
{{
  "action_type": "classify",
  "label": "payment_issue",
  "urgency": "high",
  "team": "billing",
  "follow_up": false,
  "reply_text": ""
}}
"""
    try:
        response = openai_client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.5
        )
        result = response.choices[0].message.content.strip()
        # Parse JSON
        import json
        action_data = json.loads(result)
        return EmailAction(**action_data)
    except Exception as e:
        print(f"GPT-4 error: {e}. Falling back to rule-based.")
        return rule_based_policy(observation)


def rule_based_policy(observation) -> EmailAction:
    """Improved rule-based policy with keyword scoring."""
    text = (observation.subject + " " + observation.body).lower()
    
    scores = {
        "payment_issue": 0,
        "software_crash": 0,
        "query": 0,
        "bug": 0,
        "feature_request": 0,
        "account_issue": 0,
        "refund_request": 0
    }
    
    keywords = {
        "payment_issue": [("payment", 3), ("billing", 3), ("charge", 3), ("invoice", 2), ("money", 2), ("card", 2), ("declined", 3), ("checkout", 2), ("price", 1), ("cost", 1)],
        "refund_request": [("refund", 3), ("cancel", 3), ("subscription", 3), ("chargeback", 3), ("dispute", 3), ("money back", 3), ("unauthorized charge", 3), ("twice", 2), ("expectations", 1)],
        "software_crash": [("crash", 3), ("freeze", 3), ("hang", 3), ("not responding", 3), ("closes unexpectedly", 3), ("startup", 2), ("uploading", 2), ("error", 2), ("fail", 2)],
        "bug": [("bug", 3), ("glitch", 3), ("not working", 2), ("slow", 2), ("performance", 2), ("issue", 1), ("problem", 1), ("data not saving", 2), ("search not working", 2)],
        "account_issue": [("account locked", 3), ("profile update", 3), ("verification", 3), ("access denied", 3), ("login", 2), ("password", 2), ("locked", 3), ("can't update", 2), ("link not working", 2)],
        "query": [("how", 1), ("help", 1), ("question", 2), ("support", 1), ("guide", 1), ("tutorial", 1), ("what", 1), ("can you", 1), ("please", 1), ("assist", 1), ("info", 1), ("information", 1), ("enable", 1), ("set up", 1), ("find", 1)],
        "feature_request": [("feature", 3), ("suggestion", 3), ("add", 1), ("improve", 2), ("request", 2), ("enhancement", 3), ("would be nice", 2), ("please add", 3), ("new option", 2), ("integration", 2), ("push notifications", 2), ("dark mode", 2), ("export", 2)]
    }
    
    # Weighted scoring
    for category, kw_list in keywords.items():
        for keyword, weight in kw_list:
            if keyword in text:
                scores[category] += weight
    
    best_score = max(scores.values())
    
    # Priority order for ties
    PRIORITY = ["account_issue", "payment_issue", "refund_request", "software_crash", "bug", "feature_request", "query"]
    
    if best_score == 0:
        best = "query"
    else:
        for category in PRIORITY:
            if scores[category] == best_score:
                best = category
                break
        else:
            best = max(scores, key=scores.get)
    
    # Map to urgency and team
    label_to_details = {
        "payment_issue": ("high", "billing"),
        "refund_request": ("high", "billing"),
        "software_crash": ("medium", "engineering"),
        "bug": ("medium", "engineering"),
        "account_issue": ("high", "support"),
        "query": ("low", "support"),
        "feature_request": ("low", "engineering")
    }
    
    urgency, team = label_to_details[best]
    return EmailAction(action_type="classify", label=best, urgency=urgency, team=team)


def run_task(task: str):
    print("START")
    env = EmailTriageEnv(base_url=OPENENV_BASE_URL).sync()
    result = env.reset(task=task, seed=42)
    actions = []
    while not result.done:
        action = gpt_policy(result.observation)
        actions.append(action)
        result = env.step(action)
        print(f"STEP {len(actions)}: {action.action_type} -> Reward: {result.reward}")
    state = env.state()
    if task == "easy":
        score = grade_task_easy(actions, state)
    elif task == "medium":
        score = grade_task_medium(actions, state)
    else:
        score = grade_task_hard(actions, state)
    print("END")
    print(f"{task.capitalize()} Score: {score:.2f}")
    env.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", choices=["easy", "medium", "hard"], default="easy")
    args = parser.parse_args()
    run_task(args.task)