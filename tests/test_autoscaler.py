"""Tests for the ZI Pod Autoscaler."""

import pytest

from src.mock_k8s import MockK8sClient


@pytest.fixture
def client(tmp_path):
    """Create a MockK8sClient with a temp state file."""
    state_file = tmp_path / "state.json"
    return MockK8sClient(state_file=str(state_file))


def test_initial_state_has_two_pods(client):
    pods = client.get_pods()
    assert len(pods) == 2


def test_scale_up_increases_pod_count(client):
    initial = len(client.get_pods())
    client.scale_up(3)
    assert len(client.get_pods()) == initial + 3


def test_scale_down_decreases_pod_count(client):
    client.scale_up(4)  # now 6 pods
    client.scale_down(2)
    assert len(client.get_pods()) == 4


def test_scale_down_does_not_go_below_zero(client):
    # Start with 2 pods, try to remove 10
    removed = client.scale_down(10)
    assert len(removed) == 2
    assert len(client.get_pods()) == 0


def test_get_metrics_returns_correct_structure(client):
    metrics = client.get_metrics()
    assert "total_pods" in metrics
    assert "avg_cpu" in metrics
    assert "avg_memory" in metrics
    assert "max_cpu" in metrics
    assert "max_memory" in metrics
    assert metrics["total_pods"] == 2


def test_get_metrics_empty_state(client):
    client.scale_down(10)  # remove all
    metrics = client.get_metrics()
    assert metrics["total_pods"] == 0
    assert metrics["avg_cpu"] == 0.0
    assert metrics["avg_memory"] == 0


def test_simulate_load_changes_metrics(client):
    before = client.get_metrics()
    # Run simulate_load multiple times to ensure at least one change
    changed = False
    for _ in range(5):
        client.simulate_load()
        after = client.get_metrics()
        if after["avg_cpu"] != before["avg_cpu"] or after["avg_memory"] != before["avg_memory"]:
            changed = True
            break
    assert changed, "simulate_load should change at least some metrics"


def test_reset_restores_two_pods(client):
    client.scale_up(10)
    assert len(client.get_pods()) == 12
    client.reset()
    assert len(client.get_pods()) == 2


def test_pod_structure(client):
    pods = client.get_pods()
    pod = pods[0]
    assert "name" in pod
    assert "status" in pod
    assert "cpu_usage" in pod
    assert "memory_usage" in pod
    assert pod["status"] == "Running"
    assert pod["name"].startswith("worker-pod-")
