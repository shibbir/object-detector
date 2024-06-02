import os
import shutil
import cloudinary
import cloudinary.api
from cloudinary.uploader import upload, destroy
from ultralytics import YOLO
from ultralytics import RTDETR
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
    response = upload(file.file, folder = CLOUDINARY_ASSET_FOLDER)
    return jsonable_encoder(response)

@app.get("/api/files")
async def get_files():
    response = cloudinary.api.resources(type = "upload", prefix = CLOUDINARY_ASSET_FOLDER)
    return jsonable_encoder(response)

@app.get("/api/files/{asset_id}")
async def get_file(asset_id: str):
    return cloudinary.api.resource_by_asset_id(asset_id)

@app.delete("/api/files/{asset_id}")
async def destroy_file(asset_id: str):
    file = cloudinary.api.resource_by_asset_id(asset_id)
    destroy(file["public_id"])

@app.get("/api/analyze/{asset_id}")
async def analyze(asset_id: str, algorithm: str):
    file = cloudinary.api.resource_by_asset_id(asset_id)
    predicted_file = f"{file["asset_id"]}-predicted.jpg"

    if(algorithm == "YOLOv8"):
        model = YOLO("yolov8n.pt")
        model.train(data="coco8.yaml", epochs=3)

        results = model([file["secure_url"]])
        results[0].save(filename=predicted_file)

        print(results[0].boxes.xyxyn)

        shutil.copyfile(predicted_file, f"static/{predicted_file}")
        os.remove(predicted_file)

    if(algorithm == "RTDETR"):
        model = RTDETR("rtdetr-l.pt")
        model.train(data="coco8.yaml", epochs=3)
        results = model([file["secure_url"]])
        results[0].save(filename=predicted_file)
        shutil.copyfile(predicted_file, f"static/{predicted_file}")
        os.remove(predicted_file)

    return {
        "algorithm": algorithm,
        "original_file": file["secure_url"],
        "predicted_file": predicted_file
    }

app.mount("/", StaticFiles(directory="static", html=True), name="static")
