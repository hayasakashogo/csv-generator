from __future__ import annotations

import csv
import io
import os
import tempfile
import uuid
from typing import Optional

import yaml
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from src import bank_processor, card_processor, fixed_entries
from src.smart_formatter import to_smart_row

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIST = os.path.join(BASE_DIR, "frontend", "dist")


def load_yaml(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def row_to_dict(row: list[str], source: str) -> dict:
    debit = row[4]
    credit = row[10]
    return {
        "id": str(uuid.uuid4()),
        "source": source,
        "date": row[3],
        "debit_account": debit,
        "debit_tax": row[7],
        "amount": int(row[8]) if row[8] else 0,
        "credit_account": credit,
        "credit_tax": row[13],
        "memo": row[16],
        "needs_review": debit.startswith("!") or credit.startswith("!"),
    }


def dict_to_row(d: dict) -> list[str]:
    amount = str(d["amount"])
    return [
        "2000", "", "",
        d["date"],
        d["debit_account"], "", "",
        d["debit_tax"],
        amount, "",
        d["credit_account"], "", "",
        d["credit_tax"],
        amount, "",
        d["memo"][:30],
    ]


app = FastAPI(title="やよい仕訳CSV生成ツール")


@app.post("/api/process")
async def process(
    year: int = Form(...),
    month: int = Form(...),
    card_file: Optional[UploadFile] = File(None),
    bank_file: Optional[UploadFile] = File(None),
):
    config = load_yaml(os.path.join(BASE_DIR, "config.yaml"))
    rules = load_yaml(os.path.join(BASE_DIR, "rules.yaml"))

    result: dict[str, list[dict]] = {"card": [], "bank": [], "fixed": []}

    for upload, source, rule_key in [
        (card_file, "card", "card_rules"),
        (bank_file, "bank", "bank_rules"),
    ]:
        if upload is None or upload.filename == "":
            continue
        content = await upload.read()
        suffix = os.path.splitext(upload.filename)[1] or ".csv"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(content)
            tmp_path = tmp.name
        try:
            if source == "card":
                rows = card_processor.process(tmp_path, config, rules[rule_key])
            else:
                rows = bank_processor.process(tmp_path, config, rules[rule_key])
            result[source] = [row_to_dict(r, source) for r in rows]
        finally:
            os.unlink(tmp_path)

    fixed_rows = fixed_entries.process(year, month, rules["fixed_entries"])
    result["fixed"] = [row_to_dict(r, "fixed") for r in fixed_rows]

    return result


class ExportRequest(BaseModel):
    rows: list[dict]
    year: int
    month: int


@app.post("/api/export")
async def export(req: ExportRequest):
    buf = io.StringIO()
    writer = csv.writer(buf, quoting=csv.QUOTE_ALL)
    for row_dict in req.rows:
        smart = to_smart_row(row_dict)
        if smart is not None:
            writer.writerow(smart)

    csv_bytes = buf.getvalue().encode("cp932", errors="replace")

    ym = f"{req.year}{req.month:02d}"
    out_dir = os.path.join(BASE_DIR, "output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"smart_{ym}.csv")
    with open(out_path, "wb") as f:
        f.write(csv_bytes)

    filename = f"smart_{ym}.csv"
    return StreamingResponse(
        io.BytesIO(csv_bytes),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# 静的ファイル配信（本番ビルド時のみ）
if os.path.exists(FRONTEND_DIST):
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIST, "assets")), name="assets")

    @app.get("/")
    async def root():
        return FileResponse(os.path.join(FRONTEND_DIST, "index.html"))

    @app.get("/{full_path:path}")
    async def spa_fallback(full_path: str):
        return FileResponse(os.path.join(FRONTEND_DIST, "index.html"))
