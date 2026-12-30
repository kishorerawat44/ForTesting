from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.campaign import Campaign
from app.schemas.common import ImportConfirmRequest, ImportPreview, ImportReport
from app.services import excel_import

router = APIRouter(prefix="/imports", tags=["imports"])

# Preview data is held in memory keyed by a token so the confirm step can
# re-parse the exact bytes the user reviewed. (Local app, single user.)
_PREVIEWS: dict[str, tuple[bytes, str, dict[str, str | None]]] = {}


@router.post("/preview", response_model=ImportPreview)
async def preview(file: UploadFile = File(...)):
    raw = await file.read()
    excel_import.validate_upload(file.filename or "", len(raw), settings.max_upload_mb)
    parsed = excel_import.read_sheet(raw, file.filename or "upload")
    mapping = excel_import.suggest_mapping(parsed.headers)
    preview_data = excel_import.build_preview(parsed, mapping)
    token = f"{file.filename}:{len(raw)}:{id(raw)}"
    _PREVIEWS[token] = (raw, file.filename or "upload", mapping)
    preview_data["filename"] = token  # client echoes this token back on confirm
    return preview_data


@router.post("/confirm", response_model=ImportReport)
def confirm(payload: ImportConfirmRequest, db: Session = Depends(get_db)):
    entry = _PREVIEWS.get(payload.filename)
    if entry is None:
        raise HTTPException(
            status_code=400,
            detail="Preview not found. Please upload the file again (previews expire on restart).",
        )
    raw, filename, _ = entry
    parsed = excel_import.read_sheet(raw, filename)
    mapping = {k: v for k, v in payload.mapping.items()}
    if db.get(Campaign, payload.campaign_id) is None:
        raise HTTPException(status_code=404, detail="Campaign not found.")
    report = excel_import.import_rows(
        db,
        campaign_id=payload.campaign_id,
        parsed=parsed,
        mapping=mapping,
        selected_rows=payload.selected_rows,
        skip_duplicates=payload.skip_duplicates,
    )
    return report
