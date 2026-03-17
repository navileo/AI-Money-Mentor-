from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import tempfile, os
from services.parser import parse_cams_pdf
from services.finance import build_portfolio_summary
from services.ai import get_ai_recommendation

router = APIRouter()

portfolio_cache = {}  # In production use Redis or a DB

@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    # Save to temp file and parse
    # Create a temporary file that is not automatically deleted on close, so we can pass the path to pdfplumber
    fd, tmp_path = tempfile.mkstemp(suffix=".pdf")
    os.close(fd) # Close the file descriptor, we will write to it using file.read()

    try:
        with open(tmp_path, "wb") as tmp:
            content = await file.read()
            tmp.write(content)

        holdings = parse_cams_pdf(tmp_path)
        if not holdings:
            raise HTTPException(status_code=422, detail="Could not extract fund data from PDF. Please check the file.")
        summary = build_portfolio_summary(holdings)
        # Cache it with a simple key (use session tokens in production)
        session_id = str(hash(file.filename + str(len(holdings))))
        portfolio_cache[session_id] = summary
        return {"session_id": session_id, "summary": summary}
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


class RecommendRequest(BaseModel):
    session_id: str
    health_score: dict = None

@router.post("/recommend")
async def recommend(req: RecommendRequest):
    summary = portfolio_cache.get(req.session_id)
    if not summary:
        raise HTTPException(status_code=404, detail="Portfolio not found. Please upload again.")
    advice = await get_ai_recommendation(summary, req.health_score)
    return {"recommendation": advice}
