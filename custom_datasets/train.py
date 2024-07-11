import sys
from ultralytics import YOLO

model = YOLO(sys.argv[1])

model.train(
    data="./custom_datasets/dataset.yaml",
    epochs=1,
    imgsz=640,
    device="cpu"
)
