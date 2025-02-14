import sys, torch
from ultralytics import YOLO

if __name__ == "__main__":
    model = YOLO(sys.argv[1])
    device="cuda" if torch.cuda.is_available() else "cpu"

    model.train(
        data="./scripts/dataset.yaml",
        epochs=40,
        imgsz=640,
        cache="disk",
        batch=-1,
        freeze=10,
        device=device
    )
