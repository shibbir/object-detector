import os, shutil
import cloudinary, cloudinary.api
from cloudinary.uploader import upload, destroy
from ultralytics import YOLO, RTDETR
from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile
from fastapi.staticfiles import StaticFiles
from fastapi.encoders import jsonable_encoder

load_dotenv()
app = FastAPI()
cloudinary.config(secure=True)

CLOUDINARY_ASSET_FOLDER = "autonomous_driving"

@app.post("/api/files")
async def upload_file(file: UploadFile):
    resource_type = "image"
    if "video" in file.content_type:
        resource_type = "video"

    response = upload(file.file, folder = CLOUDINARY_ASSET_FOLDER, resource_type = resource_type)
    return jsonable_encoder(response)

@app.get("/api/files")
async def get_files():
    image_response = cloudinary.api.resources(type = "upload", prefix = CLOUDINARY_ASSET_FOLDER)
    video_response = cloudinary.api.resources(type = "upload", prefix = CLOUDINARY_ASSET_FOLDER, resource_type = "video")
    return (image_response["resources"] + video_response["resources"])

@app.get("/api/files/{asset_id}")
async def get_file(asset_id: str):
    return cloudinary.api.resource_by_asset_id(asset_id)

@app.delete("/api/files/{asset_id}")
async def destroy_file(asset_id: str):
    file = cloudinary.api.resource_by_asset_id(asset_id)
    destroy(file["public_id"], resource_type = file["resource_type"], invalidate = True)

@app.get("/api/analyze/{asset_id}")
async def analyze(asset_id: str, algorithm: str):
    file = cloudinary.api.resource_by_asset_id(asset_id)
    predicted_file = None

    if(algorithm == "YOLOv8"):
        model = YOLO("yolov8n.pt")

    if(algorithm == "RT-DETR"):
        model = RTDETR("rtdetr-l.pt")

    model.train(data="coco8.yaml", epochs=3)

    if(file["resource_type"] == "image"):
        predicted_file = f"{file["asset_id"]}-predicted.jpg"
        results = model.predict([file["secure_url"]], conf=0.6, iou=0.5)
        results[0].save(filename=predicted_file)
        shutil.copy(predicted_file, "static/")
        os.remove(predicted_file)

    if(file["resource_type"] == "video"):
        results = model.track(file["secure_url"], conf=0.6, iou=0.5, save=True, project="static", name=file["asset_id"])
        response = upload(f"static/{file["asset_id"]}/{file["public_id"].split("/")[1]}.avi", folder = "autonomous_driving/results", resource_type = "video", format="mp4")
        predicted_file = response["secure_url"]
        os.remove(f"{file["public_id"].split("/")[1]}.{file["format"]}")

    return {
        "algorithm": algorithm,
        "resource_type": file["resource_type"],
        "predicted_file": predicted_file
    }

app.mount("/", StaticFiles(directory="static", html=True), name="static")
