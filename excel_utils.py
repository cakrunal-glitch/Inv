import pandas as pd
import os
from openpyxl import Workbook
from openpyxl.utils.dataframe import dataframe_to_rows

def create_excel(parsed, out_path):
    wb = Workbook()
    ws = wb.active
    ws.title = 'Header'
    hdr = [
        ('Supplier', parsed.get('supplier_name')),
        ('Supplier GSTIN', parsed.get('supplier_gstin')),
        ('Invoice No', parsed.get('invoice_number')),
        ('Invoice Date', parsed.get('invoice_date')),
        ('Invoice Value', parsed.get('invoice_value')),
        ('Place of Supply', parsed.get('place_of_supply')),
        ('Is E-invoice', parsed.get('is_einvoice')),
        ('Confidence', parsed.get('confidence'))
    ]
    for i,(k,v) in enumerate(hdr, start=1):
        ws.cell(row=i, column=1, value=k)
        ws.cell(row=i, column=2, value=v)

    li = parsed.get('line_items') or []
    li_df = pd.DataFrame(li)
    ws2 = wb.create_sheet('Line Items')
    if li_df.empty:
        ws2.append(['(no line items parsed)'])
    else:
        for r in dataframe_to_rows(li_df, index=False, header=True):
            ws2.append(r)

    ts = parsed.get('tax_summary') or {}
    ws3 = wb.create_sheet('Tax Summary')
    for i,(k,v) in enumerate(ts.items(), start=1):
        ws3.cell(row=i, column=1, value=k)
        ws3.cell(row=i, column=2, value=v)

    # Validation
    from validator import validate_invoice
    val = validate_invoice(parsed)
    ws4 = wb.create_sheet('Validation')
    ws4.cell(1,1,'Errors')
    r = 2
    for e in val['errors']:
        ws4.cell(r,1,str(e)); r += 1
    ws4.cell(r,1,'Flags'); r += 1
    for f in val['flags']:
        ws4.cell(r,1,str(f)); r += 1

    os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)
    wb.save(out_path)
    return out_path
