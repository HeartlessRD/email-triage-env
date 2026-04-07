from fastapi import FastAPI
from pydantic import BaseModel
from environment import EmailTriageEnvironment
from models import EmailAction

app = FastAPI(title="Email Triage Environment", description="OpenEnv email triage RL environment")
env = EmailTriageEnvironment()

class ActionModel(BaseModel):
    action_type: str
    label: str = None
    urgency: str = None
    team: str = None
    response: str = None
    follow_up: bool = None

@app.get("/")
def root():
    return {"status": "ok", "env": "email-triage"}

@app.post("/reset")
def reset(task: str = "easy", seed: int = None):
    observation = env.reset(task=task, seed=seed)
    return observation.dict()

@app.post("/step")
def step(action: ActionModel):
    email_action = EmailAction(**action.dict())
    observation = env.step(email_action)
    return observation.dict()

@app.get("/state")
def get_state():
    state = env.state()
    return state.dict()