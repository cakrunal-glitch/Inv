import re

def is_gstin_valid_format(gstin):
    if not gstin: return False
    gst = gstin.strip().upper()
    return bool(re.match(r'^\d{2}[A-Z0-9]{13}$', gst))

def check_totals(parsed):
    items = parsed.get('line_items', []) or []
    taxable = 0.0
    cgst = sgst = igst = 0.0
    for it in items:
        taxable += float(it.get('taxable_value') or 0.0)
        cgst += float(it.get('cgst') or 0.0)
        sgst += float(it.get('sgst') or 0.0)
        igst += float(it.get('igst') or 0.0)
    expected = round(taxable + cgst + sgst + igst + float(parsed.get('tax_summary', {}).get('cess_total', 0.0) or 0.0), 2)
    given = round(float(parsed.get('tax_summary', {}).get('grand_total') or parsed.get('invoice_value') or 0.0), 2)
    errors = []
    if abs(expected - given) > 1.0:
        errors.append({'type': 'TOTAL_MISMATCH', 'expected': expected, 'given': given, 'difference': round(given - expected,2)})
    return errors

def itc_eligibility(parsed, supplier_status=None):
    flags = []
    if not parsed.get('supplier_name'):
        flags.append(('MISSING_SUPPLIER_NAME','Supplier name missing'))
    gstin = parsed.get('supplier_gstin')
    if not gstin or not is_gstin_valid_format(gstin):
        flags.append(('INVALID_GSTIN','Supplier GSTIN missing/invalid format'))
    if not parsed.get('invoice_number'):
        flags.append(('MISSING_INVOICE_NUMBER','Invoice number missing'))
    if not parsed.get('invoice_date'):
        flags.append(('MISSING_DATE','Invoice date missing'))
    blocked_hsn_prefixes = ['997','998']
    for it in parsed.get('line_items', []) or []:
        hsn = str(it.get('hsn') or '')
        for p in blocked_hsn_prefixes:
            if hsn.startswith(p):
                flags.append(('ITC_BLOCKED_HSN', f'HSN {hsn} may be blocked for ITC'))
    if supplier_status == 'inactive':
        flags.append(('SUPPLIER_INACTIVE','Supplier GSTIN not active on GST portal'))
    return flags

def validate_invoice(parsed, supplier_status=None):
    errors = check_totals(parsed)
    flags = itc_eligibility(parsed, supplier_status)
    return {'errors': errors, 'flags': flags}
