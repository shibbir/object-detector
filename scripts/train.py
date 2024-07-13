import sys
from ultralytics import YOLO

model = YOLO(sys.argv[1])

model.train(
    data="./scripts/dataset.yaml",
    epochs=1,
    imgsz=640
)
