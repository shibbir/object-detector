import os, uuid, aiofiles, shutil, platform
from typing import Annotated
from dotenv import load_dotenv
import cloudinary, cloudinary.api
from moviepy.editor import VideoFileClip
from cloudinary.uploader import upload, destroy
from ultralytics import YOLO, RTDETR, YOLOWorld
from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()
app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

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

    if algorithm == "YOLOv8" or algorithm == "YOLOv9" or algorithm == "YOLOv10" or algorithm == "YOLO11":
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
        output_file = f"static/{uuid.uuid4()}.jpg"
        results = model([source_file["secure_url"]], conf=conf, iou=iou)
        results[0].save(filename=output_file)

    if(source_file["resource_type"] == "video"):
        results = model(source_file["secure_url"], conf=conf, iou=iou, save=True, project="static", name=source_file["asset_id"])
        output_file = f"static/{uuid.uuid4()}.mp4"

        if(platform.system() == "Windows"):
            video = VideoFileClip(f"static/{source_file['asset_id']}/{source_file['public_id'].split('/')[1]}.avi")
            video.write_videofile(output_file)

        if(platform.system() == "Darwin"):
            video = VideoFileClip(f"static/{source_file['asset_id']}/{source_file['public_id'].split('/')[1]}.mp4")
            video.write_videofile(output_file)

        shutil.rmtree(f"static/{source_file['asset_id']}")
        os.remove(f"{source_file['public_id'].split('/')[1]}.{source_file['format']}")

    return {
        "settings": {
            "algorithm": algorithm,
            "model": model_type,
            "conf": conf,
            "iou": iou
        },
        "resource_type": source_file["resource_type"],
        "output_file": f"http://127.0.0.1:8000/{output_file}"
    }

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
