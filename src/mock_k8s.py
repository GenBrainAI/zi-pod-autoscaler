"""Mock Kubernetes client for simulating pod scaling."""

import json
import os
import random
import uuid
from pathlib import Path


STATE_DIR = Path.home() / ".zi-autoscaler"
STATE_FILE = STATE_DIR / "state.json"


def _make_pod(name=None):
    """Create a pod dict with random resource usage."""
    if name is None:
        name = f"worker-pod-{uuid.uuid4().hex[:8]}"
    return {
        "name": name,
        "status": "Running",
        "cpu_usage": round(random.uniform(10, 40), 1),
        "memory_usage": random.randint(100, 400),
    }


def _seed_state():
    """Return initial state with 2 pods."""
    return {
        "pods": [_make_pod(), _make_pod()],
    }


class MockK8sClient:
    """Mock Kubernetes client backed by a local JSON state file."""

    def __init__(self, state_file=None):
        self.state_file = Path(state_file) if state_file else STATE_FILE
        self._ensure_state()

    def _ensure_state(self):
        """Create state dir and file if missing, seeding with 2 initial pods."""
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        if not self.state_file.exists():
            self._write_state(_seed_state())

    def _read_state(self):
        with open(self.state_file, "r") as f:
            return json.load(f)

    def _write_state(self, state):
        with open(self.state_file, "w") as f:
            json.dump(state, f, indent=2)

    def get_pods(self):
        """Return list of pod dicts with name, status, cpu_usage, memory_usage."""
        state = self._read_state()
        return state["pods"]

    def scale_up(self, count):
        """Add `count` new pods to state. Returns new total pod count."""
        state = self._read_state()
        for _ in range(count):
            state["pods"].append(_make_pod())
        self._write_state(state)
        return len(state["pods"])

    def scale_down(self, count):
        """Remove `count` pods (newest first). Returns list of removed pod names."""
        state = self._read_state()
        removed = []
        for _ in range(min(count, len(state["pods"]))):
            pod = state["pods"].pop()
            removed.append(pod["name"])
        self._write_state(state)
        return removed

    def get_metrics(self):
        """Return aggregate metrics: total_pods, avg_cpu, avg_memory, max_cpu, max_memory."""
        pods = self.get_pods()
        if not pods:
            return {
                "total_pods": 0,
                "avg_cpu": 0.0,
                "avg_memory": 0,
                "max_cpu": 0.0,
                "max_memory": 0,
            }
        cpus = [p["cpu_usage"] for p in pods]
        mems = [p["memory_usage"] for p in pods]
        return {
            "total_pods": len(pods),
            "avg_cpu": round(sum(cpus) / len(cpus), 1),
            "avg_memory": round(sum(mems) / len(mems)),
            "max_cpu": max(cpus),
            "max_memory": max(mems),
        }

    def simulate_load(self):
        """Randomly adjust cpu/memory for all pods to simulate load spikes."""
        state = self._read_state()
        for pod in state["pods"]:
            # Some pods spike, some stay stable
            if random.random() > 0.4:
                pod["cpu_usage"] = round(random.uniform(50, 95), 1)
                pod["memory_usage"] = random.randint(300, 800)
            else:
                pod["cpu_usage"] = round(random.uniform(10, 40), 1)
                pod["memory_usage"] = random.randint(100, 300)
        self._write_state(state)

    def reset(self):
        """Clear state file and re-seed with 2 initial pods."""
        self._write_state(_seed_state())
