import cv2
import uuid
import os, shutil
from dotenv import load_dotenv
import cloudinary, cloudinary.api
from cloudinary.uploader import upload, destroy
from ultralytics import YOLO, RTDETR, YOLOWorld
from fastapi import FastAPI, UploadFile
from fastapi.staticfiles import StaticFiles

load_dotenv()
app = FastAPI()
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

@app.get("/api/analyze/{asset_id}")
async def analyze(asset_id: str, algorithm: str, model_type: str, conf: float, iou: float):
    source_file = cloudinary.api.resource_by_asset_id(asset_id)
    output_file = None
    predictions = []

    if algorithm == "YOLOv8":
        model = YOLO(f"{model_type}.pt")
        # model.export(format="openvino")
        # model = YOLO(f"{model_type}_openvino_model/")

    if algorithm == "RT-DETR":
        model = RTDETR(f"{model_type}.pt")
        # model.export(format="openvino")
        # model = RTDETR(f"{model_type}_openvino_model/")

    if algorithm == "YOLO-World":
        model = YOLOWorld(f"{model_type}.pt")
        # model.export(format="openvino")
        # model = YOLOWorld(f"{model_type}_openvino_model/")

    if(source_file["resource_type"] == "image"):
        output_file = f"{uuid.uuid4()}.jpg"
        results = model([source_file["secure_url"]], conf=conf, iou=iou)
        results[0].save(filename=output_file)
        shutil.copy(output_file, "static/")
        os.remove(output_file)

    if(source_file["resource_type"] == "video"):
        # cap = cv2.VideoCapture(source_file["secure_url"])
        # while True:
        #     success, frame = cap.read()
        #     if success:
        #         results = model(frame, conf=conf, iou=iou)
        #         for box in results[0].boxes:
        #             predictions.append({
        #                 "object_type": results[0].names[box.cls[0].item()],
        #                 "probability": round(box.conf[0].item(), 2),
        #                 "coordinates": box.xyxy[0].tolist()
        #             })
        #     else:
        #         break
        results = model.track(source_file["secure_url"], conf=conf, iou=iou, save=True, project="static", name=source_file["asset_id"])
        response = upload(f"static/{source_file['asset_id']}/{source_file['public_id'].split('/')[1]}.avi", folder="output", resource_type="video")
        output_file = response["secure_url"].replace("avi", "mp4")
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

app.mount("/", StaticFiles(directory="static", html=True), name="static")
