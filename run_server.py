#!/usr/bin/env python
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import models and environment
import importlib.util
spec = importlib.util.spec_from_file_location("models", os.path.join(os.path.dirname(__file__), "models.py"))
models_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(models_module)

spec = importlib.util.spec_from_file_location("environment", os.path.join(os.path.dirname(__file__), "server", "environment.py"))
environment_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(environment_module)

from openenv.core.env_server import create_fastapi_app
import uvicorn

app = create_fastapi_app(
    environment_module.EmailTriageEnvironment,
    action_cls=models_module.EmailAction,
    observation_cls=models_module.EmailObservation
)

if __name__ == "__main__":
    port = int(os.getenv("PORT", 7860))
    print(f"Starting Email Triage OpenEnv server on http://0.0.0.0:{port}")
    print(f"API docs available at http://localhost:{port}/docs")
    uvicorn.run(app, host="0.0.0.0", port=port, reload=False)