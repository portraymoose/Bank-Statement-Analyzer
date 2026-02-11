from fastapi import APIRouter, UploadFile, File
import os
import shutil

from pdf_parser.parser import parse_pdf
from utils.json_utils import make_json_safe
from analysis.data_loader import load_transaction_data
from analysis.statistics import get_complete_analysis
from analysis.time_series import build_forecast

router = APIRouter()

UPLOAD_DIR = "uploaded_files"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        return {"error": "Файл должен быть PDF"}
    save_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    csv_path = parse_pdf(save_path)
    df = load_transaction_data(csv_path)
    analysis_raw = get_complete_analysis(df)
    analysis = make_json_safe(analysis_raw)
    forecast_raw = build_forecast(df)
    forecast = make_json_safe(forecast_raw)
    return {
        "status": "ok",
        "csv": csv_path,
        "rows": len(df),
        "columns": list(df.columns),
        "analysis": analysis,
        "forecast": forecast
    }
