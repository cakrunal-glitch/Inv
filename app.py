import os, uuid, shutil, json
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse, FileResponse
from dotenv import load_dotenv

load_dotenv()
from config import STORAGE_PATH, MAX_RETRIES
from ocr_utils import ocr_tesseract, ocr_easyocr
from extractor import extract_structured
from excel_utils import create_excel
from validator import validate_invoice
from gstn_client import gstin_status_lookup

os.makedirs(STORAGE_PATH, exist_ok=True)
app = FastAPI(title='GST Invoice Agent')

@app.post('/upload')
async def upload_invoice(file: UploadFile = File(...)):
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail='Empty file')
    job_id = str(uuid.uuid4())
    pdf_path = os.path.join(STORAGE_PATH, f"{job_id}.pdf")
    with open(pdf_path, 'wb') as f:
        f.write(contents)

    # 1) OCR
    ocr_text = ocr_tesseract(contents)
    if len(ocr_text.strip()) < 20:
        ocr_text = ocr_easyocr(contents)

    # 2) LLM parse
    parsed = await extract_structured(ocr_text)

    # 3) GSTN lookup (optional)
    supplier_status = None
    gstin = parsed.get('supplier_gstin')
    if gstin:
        try:
            supplier_status = gstin_status_lookup(gstin)
        except Exception as e:
            supplier_status = None

    # 4) Validation + agentic self-correct loop
    validation = validate_invoice(parsed, supplier_status=supplier_status)
    retries = 0
    while (validation['errors'] or parsed.get('confidence', 0) < 0.6) and retries < MAX_RETRIES:
        # re-run LLM with focused prompt (extractor handles prompt framing)
        parsed = await extract_structured(ocr_text + "\n\nPREVIOUS_PARSE:\n" + json.dumps(parsed))
        validation = validate_invoice(parsed, supplier_status=supplier_status)
        retries += 1

    # 5) Excel generation
    out_xlsx = os.path.join(STORAGE_PATH, f"{job_id}.xlsx")
    create_excel(parsed, out_xlsx)

    # 6) audit log
    with open(os.path.join(STORAGE_PATH, f"{job_id}.json"), 'w') as f:
        json.dump({'parsed': parsed, 'validation': validation}, f, indent=2, default=str)

    return JSONResponse({'job_id': job_id, 'xlsx': out_xlsx, 'validation': validation, 'parsed_summary': {'supplier': parsed.get('supplier_name'), 'invoice_no': parsed.get('invoice_number'), 'confidence': parsed.get('confidence')}})

@app.get('/download/{job_id}')
def download(job_id: str):
    path = os.path.join(STORAGE_PATH, f"{job_id}.xlsx")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail='not found')
    return FileResponse(path, media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', filename=f'{job_id}.xlsx')

# Simple manual review endpoints (GET low-confidence jobs; POST corrected parse)
@app.get('/manual/low_confidence')
def low_confidence_jobs():
    out = []
    for fn in os.listdir(STORAGE_PATH):
        if fn.endswith('.json'):
            with open(os.path.join(STORAGE_PATH, fn)) as f:
                j = json.load(f)
                parsed = j.get('parsed', {})
                if parsed.get('confidence', 1.0) < 0.6:
                    out.append({'job_id': fn.replace('.json',''), 'parsed': parsed, 'validation': j.get('validation')})
    return out

@app.post('/manual/submit')
async def manual_submit(job_id: str = Form(...), corrected_json: str = Form(...)):
    # corrected_json: stringified JSON with corrected parsed structure
    path = os.path.join(STORAGE_PATH, f"{job_id}.json")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail='job not found')
    with open(path) as f:
        data = json.load(f)
    data['parsed_corrected'] = json.loads(corrected_json)
    # regenerate excel from corrected parse
    out_xlsx = os.path.join(STORAGE_PATH, f"{job_id}_corrected.xlsx")
    create_excel(data['parsed_corrected'], out_xlsx)
    with open(path, 'w') as f:
        json.dump(data, f, indent=2, default=str)
    return {'status': 'ok', 'xlsx': out_xlsx}
