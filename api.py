from __future__ import annotations

import csv
import io
import os
import tempfile
import uuid
import yaml
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from src import card_processor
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
async def process(card_file: UploadFile = File(...)):
    config = load_yaml(os.path.join(BASE_DIR, "config.yaml"))
    rules = load_yaml(os.path.join(BASE_DIR, "rules.yaml"))

    content = await card_file.read()
    suffix = os.path.splitext(card_file.filename or "")[1] or ".csv"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(content)
        tmp_path = tmp.name
    try:
        rows = card_processor.process(tmp_path, config, rules["card_rules"])
    finally:
        os.unlink(tmp_path)

    return {"card": [row_to_dict(r, "card") for r in rows]}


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
