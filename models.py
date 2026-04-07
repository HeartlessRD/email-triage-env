from typing import Dict, List, Literal, Optional

from openenv.core.env_server import Action, Observation, State


class EmailAction(Action):
    action_type: Literal["classify", "route", "reply", "request_info", "close"]
    label: Optional[str] = None  # e.g., "bug", "billing", "payment_issue", "software_crash", "query"
    urgency: Optional[Literal["low", "medium", "high"]] = None
    team: Optional[Literal["support", "billing", "engineering"]] = None
    response: Optional[str] = None
    follow_up: Optional[bool] = None


class EmailObservation(Observation):
    email_id: str
    subject: str
    body: str
    customer_tier: Literal["free", "standard", "premium"]
    features: Dict[str, bool]  # e.g., {"contains_error": True, "has_attachment": False}
    remaining_steps: int
    task_stage: str  # "classify", "assign", "respond"
    history: List[str]


class EmailState(State):
    current_email_index: int = 0
    handled_count: int = 0
    correct_count: int = 0
    pending_followups: int = 0
    alerts_triggered: int = 0