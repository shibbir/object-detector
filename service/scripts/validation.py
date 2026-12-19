import sys, torch
from ultralytics import YOLO

if __name__ == "__main__":
    model = YOLO(sys.argv[1])
    device = "cuda" if torch.cuda.is_available() else "cpu"

    metrics = model.val(
        data="./scripts/dataset.yaml",
        imgsz=640,
        batch=16,
        conf=0.25,
        iou=0.6,
        save_json=True,
        device=device
    )

    print(metrics.box.map)
    print(metrics.box.map50)
    print(metrics.box.map75)
    print(metrics.box.maps)
