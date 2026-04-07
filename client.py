from openenv.core.env_client import EnvClient
from openenv.core.client_types import StepResult

from models import EmailAction, EmailObservation, EmailState


class EmailTriageEnv(EnvClient[EmailAction, EmailObservation, EmailState]):
    def _step_payload(self, action: EmailAction) -> dict:
        return {
            "action_type": action.action_type,
            "label": action.label,
            "urgency": action.urgency,
            "team": action.team,
            "response": action.response,
            "follow_up": action.follow_up,
        }

    def _parse_result(self, payload: dict) -> StepResult:
        obs_data = payload.get("observation", {})
        return StepResult(
            observation=EmailObservation(
                done=payload.get("done", False),
                reward=payload.get("reward"),
                email_id=obs_data.get("email_id", ""),
                subject=obs_data.get("subject", ""),
                body=obs_data.get("body", ""),
                customer_tier=obs_data.get("customer_tier", "free"),
                features=obs_data.get("features", {}),
                remaining_steps=obs_data.get("remaining_steps", 0),
                task_stage=obs_data.get("task_stage", ""),
                history=obs_data.get("history", []),
            ),
            reward=payload.get("reward"),
            done=payload.get("done", False),
        )

    def _parse_state(self, payload: dict) -> EmailState:
        return EmailState(
            episode_id=payload.get("episode_id"),
            step_count=payload.get("step_count", 0),
            current_email_index=payload.get("current_email_index", 0),
            handled_count=payload.get("handled_count", 0),
            correct_count=payload.get("correct_count", 0),
            pending_followups=payload.get("pending_followups", 0),
            alerts_triggered=payload.get("alerts_triggered", 0),
        )