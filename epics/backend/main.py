from fastapi import FastAPI, UploadFile, File
import shutil
import os
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from fastapi.middleware.cors import CORSMiddleware

from utils.ocr import extract_text
from utils.parser import extract_ingredients
from utils.classify import classify_ingredients

app = FastAPI()

# Set up CORS middleware to allow frontend requests
origins = [
    "http://localhost",
    "http://localhost:3000",
    "http://localhost:8000",
    "http://127.0.0.1",
    "http://127.0.0.1:8000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for frontend
app.mount("/static", StaticFiles(directory="../frontend"), name="static")

# Ensure temp folder exists
if not os.path.exists("temp"):
    os.makedirs("temp")

@app.get("/")
async def serve_frontend():
    return FileResponse("../frontend/index.html")

@app.post("/scan")
async def scan_product(image: UploadFile = File(...)):
    """
    1. Save uploaded image
    2. Run OCR
    3. Extract ingredients
    4. Classify safety
    """
    try:
        temp_path = f"temp/{image.filename}"

        # Save the uploaded image temporarily
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)

        print(f"Image saved to {temp_path}")

        # Run OCR
        raw_text = extract_text(temp_path)
        print(f"OCR extracted text: {raw_text[:100]}...")

        # Extract possible ingredients
        ingredients = extract_ingredients(raw_text)
        print(f"Extracted ingredients: {ingredients}")

        # Classify them
        classified = classify_ingredients(ingredients)
        print(f"Classified ingredients: {classified}")

        return {
            "raw_text": raw_text,
            "ingredients": classified
        }
    
    except Exception as e:
        print(f"Error processing image: {str(e)}")
        return {
            "error": f"Failed to process image: {str(e)}",
            "raw_text": "",
            "ingredients": []
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
