"""CLI entry point for the ZI Pod Autoscaler."""

import argparse
import sys

from src.mock_k8s import MockK8sClient


def print_pods_table(pods):
    """Print pods in a formatted table."""
    header = f"{'NAME':<30} {'STATUS':<12} {'CPU %':<10} {'MEMORY (Mi)':<12}"
    print(header)
    print("-" * len(header))
    for pod in pods:
        print(f"{pod['name']:<30} {pod['status']:<12} {pod['cpu_usage']:<10.1f} {pod['memory_usage']:<12}")


def print_metrics(metrics):
    """Print aggregate metrics."""
    print(f"\n--- Aggregate Metrics ---")
    print(f"Total Pods:    {metrics['total_pods']}")
    print(f"Avg CPU:       {metrics['avg_cpu']}%")
    print(f"Avg Memory:    {metrics['avg_memory']} Mi")
    print(f"Max CPU:       {metrics['max_cpu']}%")
    print(f"Max Memory:    {metrics['max_memory']} Mi")


def cmd_status(client):
    pods = client.get_pods()
    if not pods:
        print("No pods running.")
        return
    print_pods_table(pods)
    print_metrics(client.get_metrics())


def cmd_scale_up(client, count):
    total = client.scale_up(count)
    print(f"Scaled up by {count}. New pod count: {total}")


def cmd_scale_down(client, count):
    removed = client.scale_down(count)
    if removed:
        print(f"Removed pods: {', '.join(removed)}")
    else:
        print("No pods to remove.")
    pods = client.get_pods()
    print(f"New pod count: {len(pods)}")


def cmd_simulate_load(client):
    print("Before load simulation:")
    print_metrics(client.get_metrics())
    client.simulate_load()
    print("\nAfter load simulation:")
    print_metrics(client.get_metrics())


def cmd_reset(client):
    client.reset()
    print("State reset. 2 initial pods created.")
    cmd_status(client)


def main():
    parser = argparse.ArgumentParser(
        prog="zi-pod-autoscaler",
        description="Simulate Kubernetes pod scaling with mock metrics.",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # status
    subparsers.add_parser("status", help="Show current pod status and metrics")

    # scale
    scale_parser = subparsers.add_parser("scale", help="Scale pods up or down")
    scale_subparsers = scale_parser.add_subparsers(dest="direction", help="Scale direction")
    scale_up_parser = scale_subparsers.add_parser("up", help="Scale up")
    scale_up_parser.add_argument("count", type=int, help="Number of pods to add")
    scale_down_parser = scale_subparsers.add_parser("down", help="Scale down")
    scale_down_parser.add_argument("count", type=int, help="Number of pods to remove")

    # simulate-load
    subparsers.add_parser("simulate-load", help="Simulate load on existing pods")

    # reset
    subparsers.add_parser("reset", help="Reset state to 2 initial pods")

    args = parser.parse_args()
    client = MockK8sClient()

    if args.command == "status":
        cmd_status(client)
    elif args.command == "scale":
        if args.direction == "up":
            cmd_scale_up(client, args.count)
        elif args.direction == "down":
            cmd_scale_down(client, args.count)
        else:
            scale_parser.print_help()
    elif args.command == "simulate-load":
        cmd_simulate_load(client)
    elif args.command == "reset":
        cmd_reset(client)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
