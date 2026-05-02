# ZI Pod Autoscaler

A CLI tool that simulates Kubernetes pod scaling with mock metrics.

## Quick Start

```bash
python -m src.autoscaler status
python -m src.autoscaler scale up 3
python -m src.autoscaler scale down 1
python -m src.autoscaler simulate-load
python -m src.autoscaler reset
```

## Testing

```bash
pip install -r requirements.txt
pytest tests/ -v
```

## Docker

```bash
docker build -t zi-pod-autoscaler .
docker run zi-pod-autoscaler status
docker run zi-pod-autoscaler scale up 5
```
