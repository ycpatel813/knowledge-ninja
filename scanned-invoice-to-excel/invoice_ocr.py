"""Local-only OCR for the included demo invoice layout. Not accounting software."""
import argparse, csv, importlib, re, sys, time
from datetime import date
from decimal import Decimal
from pathlib import Path
import pymupdf
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

ROOT=Path(__file__).resolve().parent
HEADERS=["file","invoice_number","invoice_date","currency","subtotal","tax","grand_total","status","review_reason"]
PATTERNS={
 "invoice_number":r'Invoice\s+(?:No\.?|Number)\s*[:#]?\s*([A-Z]{2}[- ][0-9]{4})\b',
 "invoice_date":r'Invoice\s+Date\s*:?\s*(\d{4}-\d{2}-\d{2})\b',
 "currency":r'Currency\s*:?\s*(INR)\b',
}
for field,label in [('subtotal','Subtotal'),('tax','Tax'),('grand_total','Grand\\s+Total')]:
    PATTERNS[field]=rf'\b{label}\s*:?\s*([0-9][0-9,]*\.[0-9]{{2}})(?!\d)'

def safe(text):
    return "'"+text if isinstance(text,str) and re.match(r"^[\s]*[=+\-@]|^[\t\r\n]",text) else text

def parse(text, name):
    obj={"file":name}; issues=[]
    text=re.sub(r"<[^>]+>"," ",text).replace("–","-").replace("—","-")
    for field,rx in PATTERNS.items():
        found=list(dict.fromkeys(m.group(1) for m in re.finditer(rx,text,re.I)))
        obj[field]=found[0] if len(found)==1 else ""
        if len(found)!=1: issues.append(("missing " if not found else "ambiguous ")+field)
    if obj["invoice_date"]:
        try: date.fromisoformat(obj["invoice_date"])
        except ValueError: issues.append("invalid invoice_date");obj["invoice_date"]=""
    nums=["subtotal","tax","grand_total"]
    for k in nums:
        obj[k]=Decimal(obj[k].replace(",","")) if obj[k] else None
    if all(obj[k] is not None for k in nums) and obj["subtotal"]+obj["tax"]!=obj["grand_total"]:
        issues.append("subtotal + tax does not equal total")
    obj["status"]="REVIEW" if issues else "CHECK ORIGINAL"
    obj["review_reason"]="; ".join(issues)
    return obj

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--setup",action="store_true",help="Download upstream model and runtime. No documents sent.")
    p.add_argument("--model-dir",type=Path,default=ROOT/"model")
    p.add_argument("--input",type=Path,default=ROOT/"samples")
    p.add_argument("--out",type=Path,default=ROOT/"out")
    a=p.parse_args()
    if a.setup:
        from huggingface_hub import snapshot_download
        snapshot_download("PleIAs/Pleias-OCR",revision=MODEL_REV,allow_patterns=["pleias_ocr/*","pleias_ocr/**/*","onnx/*","LICENSE"],local_dir=a.model_dir,max_workers=4)
        print("Model and runtime ready:",a.model_dir)
        return
    if not (a.model_dir/"onnx").is_dir(): p.error("Run --setup once while online first.")
    sys.path.insert(0,str(a.model_dir.resolve()))
    import onnxruntime
    onnxruntime.disable_telemetry_events()
    ocr=importlib.import_module("pleias_ocr").PleiasOCR(str(a.model_dir.resolve()/"onnx"),threads=4,device="cpu")
    if not a.input.is_dir(): p.error("Input must be a folder.")
    files=sorted(a.input.glob("*.pdf"))
    if not files: p.error("No PDF files found.")
    a.out.mkdir(exist_ok=True,parents=True)
    audit=a.out/"audit";audit.mkdir(exist_ok=True)
    rows=[]
    for file in files:
        start=time.perf_counter()
        try:
            with pymupdf.open(file) as doc:
                if len(doc)!=1: raise ValueError("demo expects a one-page PDF")
                page=doc[0]
                print(f"{file.name}: selectable text characters = {len(page.get_text().strip())}",flush=True)
                pix=page.get_pixmap(dpi=150,alpha=False)
                img=audit/(file.stem+".png")
                pix.save(img)
            result=ocr.predict_file(str(img))
            raw=result["markdown"]
            (audit/(file.stem+".md")).write_text(raw, encoding="utf-8")
            row=parse(raw,file.name)
        except Exception as ex:
            row=dict.fromkeys(HEADERS,""); row.update(file=file.name,status="REVIEW",review_reason=f"{type(ex).__name__}: {ex}")
        rows.append(row)
        print(f'  {row["status"]}: {row["invoice_number"] or "(missing)"} | total: {row["grand_total"] if row["grand_total"] is not None else "(blank)"} | {time.perf_counter()-start:.2f}s',flush=True)
        if row["review_reason"]: print(" ", row["review_reason"],flush=True)
    with (a.out/"invoices.csv").open("w",encoding="utf-8-sig",newline="") as file:
        w=csv.DictWriter(file,HEADERS); w.writeheader();w.writerows({k:safe(v) for k,v in row.items()} for row in rows)
    wb=Workbook(); ws=wb.active;ws.title="Invoices";ws.append(HEADERS)
    for row in rows: ws.append([safe(row.get(k)) for k in HEADERS])
    ws.freeze_panes="B2";ws.auto_filter.ref=ws.dimensions
    for c in ws[1]:c.font=Font(bold=True,color="FFFFFF");c.fill=PatternFill("solid",fgColor="13364A")
    for col,w in zip("ABCDEFGHI",[16,18,17,13,14,12,15,22,62]): ws.column_dimensions[col].width=w
    for row in ws.iter_rows(min_row=2,min_col=5,max_col=7):
        for c in row:c.number_format="#,##0.00"
    for c in ws["H"][1:]:
        if c.value=="REVIEW":c.fill=PatternFill("solid",fgColor="FDE68A")
    wb.save(a.out/"invoices.xlsx")
    print("Wrote invoices.csv and invoices.xlsx")

MODEL_REV = "c156e83be3c54dd39a61e2645a4c7bdc9a6da2c3"
if __name__=="__main__": main()
