import random
import uuid
from typing import Dict, List, Optional

from openenv.core.env_server import Environment
from models import EmailAction, EmailObservation, EmailState


# Fixed dataset of 25 labeled emails
DATASET = [
    {
        "subject": "Payment failed",
        "body": "My card was declined during checkout. Error: insufficient funds.",
        "label": "payment_issue",
        "urgency": "high",
        "team": "billing",
        "customer_tier": "premium",
        "features": {"contains_error": True, "has_attachment": False},
    },
    {
        "subject": "App crashes on startup",
        "body": "Every time I open the app, it crashes immediately. Using Windows 10.",
        "label": "software_crash",
        "urgency": "medium",
        "team": "engineering",
        "customer_tier": "standard",
        "features": {"contains_error": True, "has_attachment": True},
    },
    {
        "subject": "How do I reset my password?",
        "body": "I forgot my password and can't log in. Please help.",
        "label": "query",
        "urgency": "low",
        "team": "support",
        "customer_tier": "free",
        "features": {"contains_error": False, "has_attachment": False},
    },
    {
        "subject": "Bug: Search not working",
        "body": "The search bar returns no results even for valid queries.",
        "label": "bug",
        "urgency": "medium",
        "team": "engineering",
        "customer_tier": "premium",
        "features": {"contains_error": False, "has_attachment": False},
    },
    {
        "subject": "Feature request: Dark mode",
        "body": "Please add dark mode to the app. It would be great for night use.",
        "label": "feature_request",
        "urgency": "low",
        "team": "engineering",
        "customer_tier": "standard",
        "features": {"contains_error": False, "has_attachment": False},
    },
    {
        "subject": "Account locked",
        "body": "My account got locked after multiple login attempts.",
        "label": "account_issue",
        "urgency": "high",
        "team": "support",
        "customer_tier": "premium",
        "features": {"contains_error": True, "has_attachment": False},
    },
    {
        "subject": "Refund request",
        "body": "I want to cancel my subscription and get a refund.",
        "label": "refund_request",
        "urgency": "high",
        "team": "billing",
        "customer_tier": "standard",
        "features": {"contains_error": False, "has_attachment": True},
    },
    {
        "subject": "Card declined",
        "body": "Payment processing error on your website.",
        "label": "payment_issue",
        "urgency": "high",
        "team": "billing",
        "customer_tier": "free",
        "features": {"contains_error": True, "has_attachment": False},
    },
    {
        "subject": "Software freezing",
        "body": "The app freezes when I try to save my work.",
        "label": "software_crash",
        "urgency": "medium",
        "team": "engineering",
        "customer_tier": "premium",
        "features": {"contains_error": True, "has_attachment": False},
    },
    {
        "subject": "Login help",
        "body": "How do I enable two-factor authentication?",
        "label": "query",
        "urgency": "low",
        "team": "support",
        "customer_tier": "standard",
        "features": {"contains_error": False, "has_attachment": False},
    },
    {
        "subject": "UI glitch",
        "body": "There's a visual glitch on the dashboard.",
        "label": "bug",
        "urgency": "medium",
        "team": "engineering",
        "customer_tier": "free",
        "features": {"contains_error": False, "has_attachment": False},
    },
    {
        "subject": "Add export option",
        "body": "Can you add an export to PDF feature?",
        "label": "feature_request",
        "urgency": "low",
        "team": "engineering",
        "customer_tier": "premium",
        "features": {"contains_error": False, "has_attachment": False},
    },
    {
        "subject": "Profile update failed",
        "body": "I can't update my profile information.",
        "label": "account_issue",
        "urgency": "high",
        "team": "support",
        "customer_tier": "standard",
        "features": {"contains_error": True, "has_attachment": False},
    },
    {
        "subject": "Cancel subscription",
        "body": "The service didn't meet my expectations, please refund.",
        "label": "refund_request",
        "urgency": "high",
        "team": "billing",
        "customer_tier": "free",
        "features": {"contains_error": False, "has_attachment": False},
    },
    {
        "subject": "Billing error",
        "body": "I was charged twice for my subscription. Please refund.",
        "label": "payment_issue",
        "urgency": "high",
        "team": "billing",
        "customer_tier": "premium",
        "features": {"contains_error": False, "has_attachment": True},
    },
    {
        "subject": "Crash report",
        "body": "Crash occurred while uploading a file.",
        "label": "software_crash",
        "urgency": "medium",
        "team": "engineering",
        "customer_tier": "standard",
        "features": {"contains_error": True, "has_attachment": True},
    },
    {
        "subject": "Account access issue",
        "body": "I need help setting up my account.",
        "label": "query",
        "urgency": "low",
        "team": "support",
        "customer_tier": "free",
        "features": {"contains_error": False, "has_attachment": False},
    },
    {
        "subject": "Data not saving",
        "body": "My data isn't being saved properly.",
        "label": "bug",
        "urgency": "medium",
        "team": "engineering",
        "customer_tier": "premium",
        "features": {"contains_error": True, "has_attachment": False},
    },
    {
        "subject": "Mobile app suggestion",
        "body": "I suggest adding push notifications.",
        "label": "feature_request",
        "urgency": "low",
        "team": "engineering",
        "customer_tier": "standard",
        "features": {"contains_error": False, "has_attachment": False},
    },
    {
        "subject": "Verification problem",
        "body": "Email verification link is not working.",
        "label": "account_issue",
        "urgency": "high",
        "team": "support",
        "customer_tier": "free",
        "features": {"contains_error": True, "has_attachment": False},
    },
    {
        "subject": "Chargeback dispute",
        "body": "Dispute: unauthorized charge on my card.",
        "label": "refund_request",
        "urgency": "high",
        "team": "billing",
        "customer_tier": "premium",
        "features": {"contains_error": False, "has_attachment": True},
    },
    {
        "subject": "Subscription charge failed",
        "body": "Unable to update payment method.",
        "label": "payment_issue",
        "urgency": "high",
        "team": "billing",
        "customer_tier": "standard",
        "features": {"contains_error": True, "has_attachment": False},
    },
    {
        "subject": "App not responding",
        "body": "App closes unexpectedly during use.",
        "label": "software_crash",
        "urgency": "medium",
        "team": "engineering",
        "customer_tier": "free",
        "features": {"contains_error": True, "has_attachment": False},
    },
    {
        "subject": "Feature question",
        "body": "Where can I find the user manual?",
        "label": "query",
        "urgency": "low",
        "team": "support",
        "customer_tier": "premium",
        "features": {"contains_error": False, "has_attachment": False},
    },
    {
        "subject": "Performance issue",
        "body": "The app is running very slowly.",
        "label": "bug",
        "urgency": "medium",
        "team": "engineering",
        "customer_tier": "standard",
        "features": {"contains_error": False, "has_attachment": False},
    },
    {
        "subject": "Integration request",
        "body": "Please integrate with Google Calendar.",
        "label": "feature_request",
        "urgency": "low",
        "team": "engineering",
        "customer_tier": "free",
        "features": {"contains_error": False, "has_attachment": False},
    },
    {
        "subject": "Access denied",
        "body": "I'm getting access denied errors.",
        "label": "account_issue",
        "urgency": "high",
        "team": "support",
        "customer_tier": "premium",
        "features": {"contains_error": True, "has_attachment": False},
    },
]


class EmailTriageEnvironment(Environment):
    SUPPORTS_CONCURRENT_SESSIONS = True
    MAX_STEPS = 50

    def __init__(self):
        self._emails = []
        self._current_index = 0
        self._history = []
        self._task = "easy"
        self._state = EmailState(
            episode_id="",
            step_count=0,
            current_email_index=0,
            handled_count=0,
            correct_count=0,
            pending_followups=0,
            alerts_triggered=0,
        )

    def reset(self, seed: Optional[int] = None, episode_id: Optional[str] = None, task: str = "easy", **kwargs) -> EmailObservation:
        if seed:
            random.seed(seed)
        self._task = task
        # Use fixed dataset, shuffled for variety
        shuffled_dataset = DATASET.copy()
        random.shuffle(shuffled_dataset)
        self._emails = shuffled_dataset[:5]  # 5 emails per episode
        self._current_index = 0
        self._history = []
        self._state = EmailState(
            episode_id=episode_id or str(uuid.uuid4()),
            step_count=0,
            current_email_index=0,
            handled_count=0,
            correct_count=0,
            pending_followups=0,
            alerts_triggered=0,
        )
        email = self._emails[0]
        return EmailObservation(
            done=False,
            reward=None,
            email_id=f"email_{0}",
            subject=email["subject"],
            body=email["body"],
            customer_tier=email["customer_tier"],
            features=email["features"],
            remaining_steps=self.MAX_STEPS,
            task_stage="classify",
            history=[],
        )

    def step(self, action: EmailAction, timeout_s: Optional[float] = None, **kwargs) -> EmailObservation:
        self._state.step_count += 1
        email = self._emails[self._current_index]
        reward = self._calculate_reward(action, email)
        self._history.append(f"Action: {action.action_type} on {email['subject']}")

        # Update state
        if action.action_type in ["classify", "route", "reply", "close"]:
            self._state.handled_count += 1
            if reward > 0:
                self._state.correct_count += 1
        if action.follow_up:
            self._state.pending_followups += 1

        # Check done
        done = self._current_index >= len(self._emails) - 1 or self._state.step_count >= self.MAX_STEPS
        if not done:
            self._current_index += 1
            next_email = self._emails[self._current_index]
            task_stage = "classify" if self._task == "easy" else "assign" if self._task == "medium" else "respond"
            return EmailObservation(
                done=False,
                reward=reward,
                email_id=f"email_{self._current_index}",
                subject=next_email["subject"],
                body=next_email["body"],
                customer_tier=next_email["customer_tier"],
                features=next_email["features"],
                remaining_steps=self.MAX_STEPS - self._state.step_count,
                task_stage=task_stage,
                history=self._history[-5:],  # Last 5 actions
            )
        else:
            return EmailObservation(
                done=True,
                reward=reward,
                email_id="",
                subject="",
                body="",
                customer_tier="free",
                features={},
                remaining_steps=0,
                task_stage="done",
                history=self._history,
            )

    @property
    def state(self) -> EmailState:
        return self._state

    def _calculate_reward(self, action: EmailAction, email: Dict) -> float:
        reward = 0.0
        if self._task == "easy":
            if action.label == email["label"]:
                reward += 0.5
            if action.urgency == email["urgency"]:
                reward += 0.5
        elif self._task == "medium":
            if action.team == email["team"]:
                reward += 0.8
            if action.action_type in ["reply", "request_info", "escalate"]:
                reward += 0.2
        else:  # hard
            if action.follow_up and email["urgency"] == "high":
                reward += 0.3
            if action.action_type == "close" and email["urgency"] == "low":
                reward += 0.6
            if email["customer_tier"] == "premium" and action.urgency != "high":
                reward -= 0.5
        reward -= 0.1  # Step penalty
        return reward