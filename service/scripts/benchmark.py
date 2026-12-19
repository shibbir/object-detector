import sys, torch
from ultralytics.utils.benchmarks import benchmark

if __name__ == "__main__":
    device = "cuda" if torch.cuda.is_available() else "cpu"

    benchmark(
        model=sys.argv[1],
        data="./scripts/dataset.yaml",
        imgsz=640,
        half=False,
        verbose=True,
        device=device
    )
