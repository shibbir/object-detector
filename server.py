from typing import Final
from dotenv import load_dotenv
from ultralytics import YOLO
from fastapi import FastAPI, UploadFile
from fastapi.staticfiles import StaticFiles
from fastapi.encoders import jsonable_encoder
import cloudinary
import cloudinary.api
from cloudinary.uploader import upload, destroy

load_dotenv()
app = FastAPI()
cloudinary.config(secure=True)

CLOUDINARY_ASSET_FOLDER: Final[str] = "autonomous_driving"

@app.get("/api/files")
async def get_files():
    response = cloudinary.api.resources(type = "upload", prefix = CLOUDINARY_ASSET_FOLDER)
    return jsonable_encoder(response)

@app.post("/api/files")
async def upload_file(file: UploadFile):
    response = upload(file.file, folder = CLOUDINARY_ASSET_FOLDER)
    return jsonable_encoder(response)

@app.delete("/api/files/{public_id}")
async def destroy_file(public_id):
    destroy(public_id)

@app.get("/api/analyze")
async def analyze(public_id: str, algorithm: str):
    file = cloudinary.api.resource(public_id)

    model = YOLO("yolov8n.yaml")
    model = YOLO("yolov8n.pt")

    results = model.train(data="coco8.yaml", epochs=2)
    results = model.val()
    results = model(file["secure_url"])

    success = model.export(format="onnx")

    return {
        "file": file,
        "algorithm": algorithm
    }

app.mount("/", StaticFiles(directory="static", html=True), name="static")
