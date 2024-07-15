import os, uuid, cv2, aiofiles, shutil
from typing import Annotated
from dotenv import load_dotenv
import cloudinary, cloudinary.api
from cloudinary.uploader import upload, destroy
from ultralytics import YOLO, RTDETR, YOLOWorld
from fastapi import FastAPI, File, Form, UploadFile, WebSocket
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

cloudinary.config(secure=True)

CLOUDINARY_ASSET_FOLDER = "autonomous_driving"

@app.post("/api/files")
async def upload_file(file: UploadFile):
    response = upload(file.file, folder=CLOUDINARY_ASSET_FOLDER, resource_type="video" if "video" in file.content_type else "image")
    return response

@app.get("/api/files")
async def get_files():
    image_response = cloudinary.api.resources(type="upload", prefix=CLOUDINARY_ASSET_FOLDER)
    video_response = cloudinary.api.resources(type="upload", prefix=CLOUDINARY_ASSET_FOLDER, resource_type="video")
    return (image_response["resources"] + video_response["resources"])

@app.get("/api/files/{asset_id}")
async def get_file(asset_id: str):
    return cloudinary.api.resource_by_asset_id(asset_id)

@app.delete("/api/files/{asset_id}")
async def destroy_file(asset_id: str):
    file = cloudinary.api.resource_by_asset_id(asset_id)
    destroy(file["public_id"], resource_type=file["resource_type"], invalidate=True)

@app.post("/api/analyze/{asset_id}")
async def analyze(asset_id: str, algorithm: Annotated[str, Form()], model_type: Annotated[str, Form()], conf: Annotated[float, Form()], iou: Annotated[float, Form()], file: Annotated[UploadFile, File()] = None):
    source_file = cloudinary.api.resource_by_asset_id(asset_id)
    output_file = None
    predictions = []

    if algorithm == "YOLOv8":
        if(model_type == "yolo-custom"):
            contents = file.file.read()
            with open(file.filename, 'wb') as f:
                f.write(contents)
            model = YOLO(file.filename)
        else:
            model = YOLO(model_type)

    if algorithm == "RT-DETR":
        model = RTDETR(model_type)

    if algorithm == "YOLO-World":
        model = YOLOWorld(model_type)

    if(source_file["resource_type"] == "image"):
        output_file = f"{uuid.uuid4()}.jpg"
        results = model([source_file["secure_url"]], conf=conf, iou=iou)
        results[0].save(filename=output_file)
        response = upload(output_file, folder="output", resource_type="image")
        os.remove(output_file)
        output_file = response["secure_url"]

    if(source_file["resource_type"] == "video"):
        results = model(source_file["secure_url"], conf=conf, iou=iou, save=True, project="output", name=source_file["asset_id"])
        response = upload(f"output/{source_file['asset_id']}/{source_file['public_id'].split('/')[1]}.mp4", folder="output", resource_type="video")
        # output_file = response["secure_url"].replace("avi", "mp4")
        output_file = response["secure_url"]
        # output_file = f"/{source_file['asset_id']}/{source_file['public_id'].split('/')[1]}.mp4"
        os.remove(f"{source_file['public_id'].split('/')[1]}.{source_file['format']}")

    for box in results[0].boxes:
        predictions.append({
            "object_type": results[0].names[box.cls[0].item()],
            "probability": round(box.conf[0].item(), 2),
            "coordinates": box.xyxy[0].tolist()
        })

    return {
        "settings": {
            "algorithm": algorithm,
            "model": model_type,
            "conf": conf,
            "iou": iou
        },
        "predictions": predictions,
        "resource_type": source_file["resource_type"],
        "output_file": output_file
    }

@app.get("/api/analyze-webcam")
async def analyze_webcam():
    model = YOLO("yolov8n.pt")
    cap = cv2.VideoCapture(0)
    cap.set(3, 640)
    cap.set(4, 480)

    while True:
        success, frame = cap.read()
        if not success:
            print("Can't receive frame (stream end?). Exiting ...")
            break

        results = model(frame, stream=True)

        for r in results:
            boxes = r.boxes

            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0]
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)

                cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 255), 3)

                class_name = r.names[box.cls[0].item()]
                font_scale = 1
                color = (255, 0, 0)
                thickness = 2
                cv2.putText(frame, class_name, [x1, y1], cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness)

        cv2.imshow("Webcam", frame)

        if cv2.waitKey(1) == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    while True:
        print("Hello")
        data = await websocket.receive_text()
        await websocket.send_text(f"{data}")

@app.get("/api/train-model")
async def train_model(pretrained_weight: str, epochs: int):
    model = YOLO(pretrained_weight)

    model.train(
        data="./scripts/dataset.yaml",
        epochs=epochs,
        imgsz=640
    )

@app.get("/api/datasets")
async def get_datasets():
    files = []

    if(os.path.isdir("./custom_datasets/")):
        for entry in os.scandir("./custom_datasets/"):
            if entry.name.endswith(".zip"):
                files.append(entry.name)

    return files

@app.post("/api/datasets")
async def upload_dataset(file: UploadFile):
    try:
        async with aiofiles.open(file.filename, "wb") as f:
            while contents := await file.read(1024 * 1024):
                await f.write(contents)
    except Exception:
        return {"message": "There was an error uploading the file"}
    finally:
        await file.close()
        if not os.path.isdir("./custom_datasets/"):
            os.mkdir("./custom_datasets/")
        shutil.copy2(file.filename, "./custom_datasets/")
        os.remove(file.filename)

    return file.filename
