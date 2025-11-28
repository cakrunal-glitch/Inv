import os, json, re
import httpx
from config import OPENAI_API_KEY

INVOICE_SCHEMA = {
    'supplier_name': None,
    'supplier_gstin': None,
    'invoice_number': None,
    'invoice_date': None,
    'invoice_value': None,
    'place_of_supply': None,
    'is_einvoice': False,
    'line_items': [],
    'tax_summary': {},
    'confidence': 1.0,
    'notes': ''
}

OPENAI_API_URL = 'https://api.openai.com/v1/chat/completions'

def build_prompt(ocr_text):
    system = 'You are a precise JSON extractor for Indian GST tax invoices. Return only valid JSON according to the schema described. If a field is missing, set null. Provide a confidence 0-1.'
    user = f"""
OCR_TEXT:
"""{ocr_text}"""

Return JSON with the following schema keys (supplier_name, supplier_gstin, invoice_number, invoice_date (YYYY-MM-DD), invoice_value (float), place_of_supply, is_einvoice (bool), line_items: [{'{description, hsn, qty, unit, unit_price, taxable_value, cgst, sgst, igst, cess}'}], tax_summary: {{taxable_total, cgst_total, sgst_total, igst_total, cess_total, grand_total}}, confidence, notes.

Rules:
- Dates in YYYY-MM-DD if possible.
- Numeric values as floats with two decimals.
- For ambiguous fields, provide best guess and set notes explaining ambiguity.
- Provide a confidence score.
"""
    return system, user

async def call_openai(messages, model='gpt-4o-mini'):
    headers = {'Authorization': f'Bearer {OPENAI_API_KEY}'}
    body = {'model': model, 'messages': messages, 'temperature': 0.0, 'max_tokens': 1200}
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(OPENAI_API_URL, headers=headers, json=body)
        r.raise_for_status()
        return r.json()

async def extract_structured(ocr_text):
    system, user = build_prompt(ocr_text)
    messages = [
        {'role': 'system', 'content': system},
        {'role': 'user', 'content': user}
    ]
    try:
        resp = await call_openai(messages)
        txt = resp['choices'][0]['message']['content']
        # try to extract JSON
        m = re.search(r'\{.*\}', txt, flags=re.S)
        if m:
            parsed = json.loads(m.group(0))
        else:
            parsed = json.loads(txt)
    except Exception as e:
        # fallback: minimal heuristic extraction
        parsed = INVOICE_SCHEMA.copy()
        parsed['notes'] = 'LLM failed or timed out; heuristic fallback used.'
        parsed['confidence'] = 0.2
    return parsed
