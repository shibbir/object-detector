import sys
from ultralytics.utils.benchmarks import benchmark

if __name__ == "__main__":
    benchmark(
        model=sys.argv[1],
        data="./scripts/dataset.yaml",
        imgsz=640,
        half=False,
        device=0
    )
