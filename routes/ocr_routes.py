from fastapi import APIRouter, UploadFile, File
import easyocr

router = APIRouter(prefix="/ocr", tags=["OCR"])

reader = easyocr.Reader(['en'])

@router.post("/extract")
async def extract_text(file: UploadFile = File(...)):

    image_bytes = await file.read()

    result = reader.readtext(image_bytes)

    extracted_text = ""

    for item in result:
        extracted_text += item[1] + "\n"

    return {
        "text": extracted_text
    }