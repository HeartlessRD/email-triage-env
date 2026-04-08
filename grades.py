from typing import List

from models import EmailAction, EmailState


def grade_task_easy(actions: List[EmailAction], state: EmailState) -> float:
    """Easy: Classification accuracy (label + urgency). Checked against labeled dataset."""
    return state.correct_count / len(actions) if actions else 0.0


def grade_task_medium(actions: List[EmailAction], state: EmailState) -> float:
    """Medium: Routing + strategy. Checked against labeled dataset."""
    routing_score = state.correct_count / len(actions) if actions else 0.0
    strategy_correct = sum(1 for action in actions if action.action_type in ["reply", "request_info"])
    strategy_score = strategy_correct / len(actions) if actions else 0.0
    return (routing_score + strategy_score) / 2.0


def grade_task_hard(actions: List[EmailAction], state: EmailState) -> float:
    """Hard: Follow-up + SLA."""
    resolved_on_time = state.handled_count - state.alerts_triggered
    quality = state.correct_count / state.handled_count if state.handled_count > 0 else 0.0
    sla_score = resolved_on_time / len(actions) if actions else 0.0
    return sla_score * 0.6 + quality * 0.4