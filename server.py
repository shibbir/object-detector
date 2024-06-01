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

CLOUDINARY_ASSET_FOLDER = "autonomous_driving"

@app.get("/api/files")
async def get_files():
    response = cloudinary.api.resources(type = "upload", prefix = CLOUDINARY_ASSET_FOLDER)
    return jsonable_encoder(response)

@app.post("/api/files")
async def upload_file(file: UploadFile):
    response = upload(file.file, folder = CLOUDINARY_ASSET_FOLDER)
    return jsonable_encoder(response)

@app.delete("/api/files")
async def destroy_file(public_id: str):
    destroy(public_id)

@app.get("/api/analyze")
async def analyze(public_id: str, model_type: str):
    file = cloudinary.api.resource(public_id)

    model = YOLO(model_type)
    model.train(data="coco8.yaml", epochs=3)
    result = model.predict(file["secure_url"])

    output = []

    for box in result[0].boxes:
        object_type = result[0].names[box.cls[0].item()]
        coordinates = box.xyxy[0].tolist()

        x1, y1, x2, y2 = [round(x) for x in coordinates]
        output.append([
            x1, y1, x2, y2, object_type
        ])

    return {
        "file": file["secure_url"],
        "model_type": model_type,
        "output": output
    }

app.mount("/", StaticFiles(directory="static", html=True), name="static")
