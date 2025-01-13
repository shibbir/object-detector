import sys
from ultralytics import YOLO

if __name__ == "__main__":
    model = YOLO(sys.argv[1])

    model.train(
        data="./scripts/dataset.yaml",
        epochs=50,
        imgsz=640,
        cache="disk",
        batch=-1,
        device=0
    )
