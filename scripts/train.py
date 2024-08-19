import sys
from ultralytics import YOLO

model = YOLO(sys.argv[1])

model.train(
    data="./scripts/dataset.yaml",
    epochs=40,
    imgsz=640,
    cache=True,
    batch=-1,
    device="cpu"
)
