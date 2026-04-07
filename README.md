---
title: Email Triage Environment
emoji: 🤖
sdk: docker
pinned: false
---

# Email Triage Environment

An OpenEnv RL environment for email triage tasks.

## Tasks
- **Easy**: Classify emails into correct categories (label + urgency)
- **Medium**: Route emails to correct teams with priority
- **Hard**: Manage email queue within SLA constraints

## API Endpoints
- `GET /`: Health check
- `POST /reset`: Reset environment with task and seed
- `POST /step`: Take action and get next observation
- `GET /state`: Get current state

## Usage
```python
import requests

# Reset
resp = requests.post("https://rd10dhiman-email-triage-env.hf.space/reset", json={"task": "easy", "seed": 42})
print(resp.json())

# Step
action = {"action_type": "classify", "label": "query", "urgency": "low", "team": "support"}
resp = requests.post("https://rd10dhiman-email-triage-env.hf.space/step", json=action)
print(resp.json())
```

Check out the configuration reference at https://huggingface.co/docs/hub/spaces-config-reference
    env.reset()
    response = env.call_tool("echo_message", message="Hello, OpenEnv!")
    print(response)  # Hello, OpenEnv!

# OpenSpiel environments — use standard reset/step interface
from envs.openspiel_env import OpenSpielEnv
from envs.openspiel_env.models import OpenSpielAction

with OpenSpielEnv(base_url="https://openenv-openspiel-catch.hf.space").sync() as env:
    result = env.reset()
    result = env.step(OpenSpielAction(action_id=1, game_name="catch"))
    print(result.observation.legal_actions)
```

Every standard OpenEnv environment uses the same 3-method interface: `reset()`, `step()`, `state()`.

## Links

- [OpenEnv GitHub](https://github.com/meta-pytorch/OpenEnv)
- [Environment Hub Collection](https://huggingface.co/collections/openenv/environment-hub)
- [TRL Documentation](https://huggingface.co/docs/trl)

---

## Bonus: Scaling OpenEnv

For production workloads beyond a single container, see the scaling appendix below.

### WebSocket vs HTTP

OpenEnv uses WebSocket (`/ws`) for persistent sessions instead of stateless HTTP. Each `step()` call is a lightweight frame (~0.1ms overhead) over an existing connection, vs TCP handshake overhead (~10-50ms) with HTTP.

One container handles many isolated sessions — each WebSocket connection gets its own environment instance server-side.

![WebSocket vs HTTP](https://raw.githubusercontent.com/meta-pytorch/OpenEnv/main/tutorial/images/websocket.png)

### Single Container Scaling

Before adding containers, maximize a single deployment:

| Variable | Default | Description |
|----------|---------|-------------|
| `WORKERS` | 4 | Uvicorn worker processes |
| `MAX_CONCURRENT_ENVS` | 100 | Max WebSocket sessions per worker |

With 8 workers, a single container can handle ~2,048 concurrent sessions for simple text environments.

### Multi-Container with Load Balancing

When a single container isn't enough, deploy multiple containers behind Envoy:

| Setup | Containers | Sessions/container | Total capacity |
|-------|------------|-------------------|----------------|
| Single | 1 | 100 | 100 |
| 4× containers | 4 | 100 | 400 |
| 8× containers | 8 | 100 | 800 |

### Benchmark Results

| Infrastructure | Max Concurrent (WS) | Cores | Sessions/Core |
|----------------|---------------------|-------|---------------|
| HF Spaces (free) | 128 | 2 | 64 |
| Local Uvicorn | 2,048 | 8 | 256 |
| Local Docker | 2,048 | 8 | 256 |
| SLURM multi-node | 16,384 | 96 | 171 |

![Scaling](https://raw.githubusercontent.com/meta-pytorch/OpenEnv/main/tutorial/images/scaling.png)

For full scaling experiments and code, see [burtenshaw/openenv-scaling](https://github.com/burtenshaw/openenv-scaling).

### Recommendations

- **Development / moderate load (<2K concurrent):** Single Uvicorn or Docker container. Best per-core efficiency (256 sessions/core).
- **Demos and published environments:** HF Spaces free tier, reliable up to 128 concurrent sessions.
- **Large-scale training (>2K concurrent):** Multi-node with Envoy load balancer. See [tutorial/03-scaling.md](https://github.com/meta-pytorch/OpenEnv/blob/main/tutorial/03-scaling.md).
