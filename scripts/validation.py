import sys
from ultralytics import YOLO

if __name__ == "__main__":
    model = YOLO(sys.argv[1])

    metrics = model.val(
        data="./scripts/dataset.yaml",
        imgsz=640,
        batch=16,
        conf=0.25,
        iou=0.6,
        device=0
    )

    print(metrics.box.map)  # mAP50-95
    print(metrics.box.map50)  # mAP50
    print(metrics.box.map75)  # mAP75
    print(metrics.box.maps)  # list of mAP50-95 for each category
