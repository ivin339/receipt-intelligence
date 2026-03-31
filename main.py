from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from PIL import Image
import io

from extractor import extract
from storage  import save_receipt, get_all, get_by_id
from qa        import answer

app = FastAPI(
    title="Receipt Extraction API",
    description="Extract structured data from receipt images and query them in natural language.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────
#  POST /extract
#  Upload a receipt image → structured JSON
# ─────────────────────────────────────────
@app.post("/extract")
async def extract_endpoint(file: UploadFile = File(...)):
    """
    Upload a receipt image (jpg, png, webp).
    Returns extracted fields: MENU_NM, MENU_PRICE, TOTAL_PRICE, DATE, STORE_NM.
    The result is saved automatically and a receipt_id is returned for querying.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Please upload an image (jpg, png, webp)."
        )

    try:
        img_bytes = await file.read()
        image     = Image.open(io.BytesIO(img_bytes))
        data      = extract(image)

        if "error" in data:
            raise HTTPException(status_code=422, detail=data["error"])

        rid = save_receipt({"filename": file.filename, **data})

        return {
            "receipt_id": rid,
            "filename":   file.filename,
            "extracted":  data
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")


# ─────────────────────────────────────────
#  POST /query
#  Ask a natural language question
# ─────────────────────────────────────────
class QueryRequest(BaseModel):
    question:   str
    receipt_id: str | None = None  # optional — if None, queries all receipts


@app.post("/query")
def query_endpoint(req: QueryRequest):
    """
    Ask a natural language question about extracted receipt data.

    Examples:
      { "question": "What is the total amount?" }
      { "question": "What did I eat?", "receipt_id": "ff3cdb23" }
      { "question": "Which receipt has the highest total?" }

    If receipt_id is provided, only that receipt is searched.
    If receipt_id is omitted, all stored receipts are searched.
    """
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    if req.receipt_id:
        receipt = get_by_id(req.receipt_id)
        if not receipt:
            raise HTTPException(
                status_code=404,
                detail=f"Receipt '{req.receipt_id}' not found."
            )
        receipts = [receipt]
    else:
        receipts = get_all()
        if not receipts:
            raise HTTPException(
                status_code=404,
                detail="No receipts found. Please extract a receipt first."
            )

    try:
        response = answer(req.question, receipts)
        return {
            "question":         req.question,
            "answer":           response,
            "receipts_searched": len(receipts)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)