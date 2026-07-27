from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from pipeline import save_uploads, run_analysis

load_dotenv()

app = FastAPI(title="StudyRadar API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health_check():
    return {"status": "StudyRadar backend is running"}


@app.post("/analyze")
async def analyze(files: list[UploadFile] = File(...)):
    if len(files) < 2:
        raise HTTPException(status_code=400, detail="Upload at least 2 papers to compare")
    if len(files) > 4:
        raise HTTPException(status_code=400, detail="Upload a maximum of 4 papers")

    saved_files = save_uploads(files)

    try:
        result = run_analysis(saved_files)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

    return result
