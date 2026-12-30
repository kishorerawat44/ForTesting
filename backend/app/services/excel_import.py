"""Excel / CSV import engine.

Responsibilities:
  * parse .xlsx / .xls / .csv without executing anything inside them
  * detect the header row and suggest a mapping to canonical contact fields
  * validate emails, detect duplicates / empty rows / missing websites
  * produce a preview and, on confirmation, persist contacts

Nothing here is allowed to silently drop a row: every problem becomes an issue
record that the UI can show and the user can correct.
"""
from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd
from email_validator import EmailNotValidError, validate_email

# ---------------------------------------------------------------------------
# Canonical fields and header aliases
# ---------------------------------------------------------------------------

CANONICAL_FIELDS: list[str] = [
    "company_name",
    "email",
    "website",
    "industry",
    "contact_person",
    "country",
    "additional_info",
]

FIELD_LABELS: dict[str, str] = {
    "company_name": "Company Name",
    "email": "Email Address",
    "website": "Website",
    "industry": "Industry",
    "contact_person": "Contact Person",
    "country": "Country",
    "additional_info": "Additional Information",
}

# Ordered strongest-first. Exact (normalized) matches score highest.
FIELD_ALIASES: dict[str, list[str]] = {
    "company_name": [
        "company name", "company", "organisation", "organization", "business name",
        "business", "firm", "client", "account name", "account", "company/organisation",
        "legal name", "brand",
    ],
    "email": [
        "email address", "email", "e-mail", "email id", "e mail", "mail",
        "contact email", "work email", "business email", "primary email", "email 1",
    ],
    "website": [
        "website", "website url", "web", "url", "site", "company website",
        "homepage", "web address", "link", "domain", "website link",
    ],
    "industry": [
        "industry", "sector", "vertical", "business type", "category",
        "field", "niche", "market", "industry sector",
    ],
    "contact_person": [
        "contact person", "contact", "contact name", "person", "full name",
        "name", "first name", "decision maker", "owner", "representative",
    ],
    "country": [
        "country", "region", "nation", "territory", "country/region", "location",
    ],
    "additional_info": [
        "additional information", "additional info", "notes", "comment", "comments",
        "remarks", "extra", "description", "details", "other", "notes/comments",
    ],
}

_PUNCT_RE = re.compile(r"[^a-z0-9]+")


def normalize_header(value: Any) -> str:
    """Lowercase, strip punctuation and collapse whitespace."""
    text = str(value if value is not None else "").strip().lower()
    text = _PUNCT_RE.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()


def normalize_email(value: Any) -> str | None:
    text = str(value if value is not None else "").strip().lower()
    return text or None


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------


@dataclass
class ParsedSheet:
    filename: str
    sheet_name: str | None
    headers: list[str]
    header_row: int | None  # 0-based index into raw rows
    rows: list[dict[str, Any]]  # each has "_row_number" (1-based, header excluded)
    raw_rows: list[list[Any]] = field(default_factory=list)


@dataclass
class RowIssue:
    row: int
    code: str
    message: str


@dataclass
class RowValidation:
    row_number: int
    is_empty: bool = False
    email_valid: bool = False
    email_invalid: bool = False
    duplicate_email: bool = False
    duplicate_company: bool = False
    missing_website: bool = False
    issues: list[RowIssue] = field(default_factory=list)


_SUPPORTED_EXTENSIONS = {".xlsx", ".xls", ".csv"}


class SpreadsheetError(ValueError):
    """Raised for unsupported files, empty files, or unreadable content."""


def validate_upload(filename: str, size_bytes: int, max_mb: int) -> None:
    ext = Path(filename).suffix.lower()
    if ext not in _SUPPORTED_EXTENSIONS:
        raise SpreadsheetError(
            f"Unsupported file type '{ext or '(none)'}'. Upload .xlsx, .xls or .csv."
        )
    if size_bytes <= 0:
        raise SpreadsheetError("The uploaded file is empty.")
    if size_bytes > max_mb * 1024 * 1024:
        raise SpreadsheetError(
            f"File is {size_bytes / (1024 * 1024):.1f} MB; the limit is {max_mb} MB."
        )


def read_sheet(file_bytes: bytes, filename: str) -> ParsedSheet:
    """Read the first sheet into raw rows (everything as strings)."""
    ext = Path(filename).suffix.lower()
    buf = io.BytesIO(file_bytes)

    try:
        if ext == ".csv":
            raw = _read_csv(buf)
            sheet_name = Path(filename).stem
        else:
            raw, sheet_name = _read_excel(buf, ext)
    except SpreadsheetError:
        raise
    except Exception as exc:  # noqa: BLE001 - surface any parser failure cleanly
        raise SpreadsheetError(f"Could not read '{filename}': {exc}") from exc

    if not raw:
        raise SpreadsheetError(f"'{filename}' contains no data.")

    header_row, headers = detect_header(raw)
    rows = _rows_from_raw(raw, header_row, headers)
    return ParsedSheet(
        filename=filename,
        sheet_name=sheet_name,
        headers=headers,
        header_row=header_row,
        rows=rows,
        raw_rows=raw,
    )


def _read_csv(buf: io.BytesIO) -> list[list[Any]]:
    # Sniff the delimiter; fall back to comma.
    sample = buf.read(4096)
    buf.seek(0)
    try:
        dialect = csv.Sniffer().sniff(sample.decode("utf-8-sig", errors="ignore"), delimiters=",;\t|")
        delimiter = dialect.delimiter
    except csv.Error:
        delimiter = ","
    try:
        text = buf.read().decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise SpreadsheetError("CSV is not valid UTF-8 text.") from exc
    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    return [list(r) for r in reader]


def _read_excel(buf: io.BytesIO, ext: str) -> tuple[list[list[Any]], str]:
    engine = "openpyxl" if ext == ".xlsx" else "xlrd"
    xls = pd.ExcelFile(buf, engine=engine)
    sheet_name = xls.sheet_names[0] if xls.sheet_names else Path("").stem or "Sheet1"
    frame = xls.parse(sheet_name, header=None, dtype=object)
    raw = frame.where(pd.notna(frame), None).values.tolist()
    return [[_cell_to_str(c) for c in row] for row in raw], sheet_name


def _cell_to_str(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    text = str(value).strip()
    return text or None


# ---------------------------------------------------------------------------
# Header detection and column mapping
# ---------------------------------------------------------------------------


def detect_header(raw: list[list[Any]], scan_rows: int = 15) -> tuple[int | None, list[str]]:
    """Pick the row most likely to be the header. Returns (index, headers).

    If no row looks like a header, returns (None, generated column names).
    """
    best_index: int | None = None
    best_score = 0.0

    limit = min(scan_rows, len(raw))
    for i in range(limit):
        row = raw[i]
        score = _header_score(row)
        if score > best_score:
            best_score = score
            best_index = i

    if best_index is None or best_score < 1.0:
        width = max((len(r) for r in raw), default=0)
        return None, [f"Column {i + 1}" for i in range(width)]

    headers = [_cell_to_str(c) or f"Column {i + 1}" for i, c in enumerate(raw[best_index])]
    # De-duplicate repeated header names.
    seen: dict[str, int] = {}
    cleaned: list[str] = []
    for h in headers:
        if h in seen:
            seen[h] += 1
            cleaned.append(f"{h} ({seen[h]})")
        else:
            seen[h] = 0
            cleaned.append(h)
    return best_index, cleaned


def _header_score(row: list[Any]) -> float:
    """Score how header-like a row is: text cells matching known field names."""
    cells = [normalize_header(c) for c in row if _cell_to_str(c)]
    if not cells:
        return 0.0
    known = 0
    for cell in cells:
        for aliases in FIELD_ALIASES.values():
            if cell in aliases:
                known += 1
                break
    # Ratio of recognisable headers, with a small bonus for multiple hits.
    return known / len(cells) + 0.25 * known


def suggest_mapping(headers: list[str]) -> dict[str, str | None]:
    """Suggest canonical field -> header for the detected header row."""
    normalized = {h: normalize_header(h) for h in headers}
    scored: list[tuple[float, str, str]] = []

    for field_name, aliases in FIELD_ALIASES.items():
        for header in headers:
            nh = normalized[header]
            if not nh:
                continue
            if nh == field_name or nh in aliases:
                score = 3.0
            else:
                score = _token_overlap(nh, aliases)
            if score > 0:
                scored.append((score, field_name, header))

    # Greedy assignment: highest score first, one header per field.
    scored.sort(key=lambda t: (-t[0], t[1], t[2]))
    mapping: dict[str, str | None] = {f: None for f in CANONICAL_FIELDS}
    used: set[str] = set()
    for score, field_name, header in scored:
        if field_name in mapping and mapping[field_name] is None and header not in used:
            mapping[field_name] = header
            used.add(header)
    return mapping


def _token_overlap(header: str, aliases: list[str]) -> float:
    header_tokens = set(header.split())
    if not header_tokens:
        return 0.0
    best = 0.0
    for alias in aliases:
        alias_tokens = set(alias.split())
        if not alias_tokens:
            continue
        overlap = len(header_tokens & alias_tokens) / len(header_tokens | alias_tokens)
        best = max(best, overlap)
    # Only accept meaningful overlap (avoid "name" matching everything).
    return best if best >= 0.5 else 0.0


def _rows_from_raw(
    raw: list[list[Any]], header_row: int | None, headers: list[str]
) -> list[dict[str, Any]]:
    start = 0 if header_row is None else header_row + 1
    rows: list[dict[str, Any]] = []
    data_index = 0
    for i in range(start, len(raw)):
        cells = raw[i]
        padded = list(cells) + [None] * (len(headers) - len(cells))
        record: dict[str, Any] = {"_row_number": data_index + 1}
        for header, value in zip(headers, padded):
            record[header] = _cell_to_str(value)
        rows.append(record)
        data_index += 1
    return rows


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def validate_rows(
    parsed: ParsedSheet,
    mapping: dict[str, str | None],
) -> list[RowValidation]:
    """Validate every row: empty, email syntax, duplicates, missing website."""
    results: list[RowValidation] = []
    email_counts: dict[str, int] = {}
    company_counts: dict[str, int] = {}

    for row in parsed.rows:
        values = _mapped_values(row, mapping)
        email = normalize_email(values.get("email"))
        company = _norm_company(values.get("company_name"))
        if email:
            email_counts[email] = email_counts.get(email, 0) + 1
        if company:
            company_counts[company] = company_counts.get(company, 0) + 1

    for row in parsed.rows:
        values = _mapped_values(row, mapping)
        row_number = int(row["_row_number"])
        result = RowValidation(row_number=row_number)

        result.is_empty = all(
            not str(values.get(f) or "").strip() for f in CANONICAL_FIELDS
        )

        email = normalize_email(values.get("email"))
        if email:
            try:
                validate_email(email, check_deliverability=False)
                result.email_valid = True
            except EmailNotValidError:
                result.email_invalid = True
                result.issues.append(
                    RowIssue(row_number, "invalid_email", f"'{email}' is not a valid email address.")
                )
            if email_counts.get(email, 0) > 1:
                result.duplicate_email = True
                result.issues.append(
                    RowIssue(row_number, "duplicate_email", f"Email '{email}' appears more than once.")
                )

        company = _norm_company(values.get("company_name"))
        if company and company_counts.get(company, 0) > 1:
            result.duplicate_company = True
            result.issues.append(
                RowIssue(row_number, "duplicate_company", f"Company '{company}' appears more than once.")
            )

        website = str(values.get("website") or "").strip()
        if company and not website:
            result.missing_website = True
            result.issues.append(
                RowIssue(row_number, "missing_website", "No website provided for this company.")
            )

        results.append(result)
    return results


def _mapped_values(row: dict[str, Any], mapping: dict[str, str | None]) -> dict[str, Any]:
    values: dict[str, Any] = {f: None for f in CANONICAL_FIELDS}
    for field_name, header in mapping.items():
        if header is not None and header in row:
            values[field_name] = row.get(header)
    return values


def _norm_company(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "").strip().lower())


def build_preview(parsed: ParsedSheet, mapping: dict[str, str | None]) -> dict[str, Any]:
    validations = validate_rows(parsed, mapping)
    total = len(validations)
    valid = sum(1 for v in validations if v.email_valid and not v.is_empty)
    empty = sum(1 for v in validations if v.is_empty)
    invalid_email = sum(1 for v in validations if v.email_invalid)
    dup_email_rows = [v.row_number for v in validations if v.duplicate_email]
    dup_company_rows = [v.row_number for v in validations if v.duplicate_company]
    missing_website_rows = [v.row_number for v in validations if v.missing_website]

    issues = [i for v in validations for i in v.issues]
    # One representative issue per row keeps the report readable.
    issues = list({(i.row, i.code): i for i in issues}.values())
    issues.sort(key=lambda i: (i.row, i.code))

    return {
        "filename": parsed.filename,
        "sheet_name": parsed.sheet_name,
        "headers": parsed.headers,
        "header_row": parsed.header_row,
        "suggested_mapping": mapping,
        "rows": [
            {h: r.get(h) for h in parsed.headers} | {"_row_number": r["_row_number"]}
            for r in parsed.rows
        ],
        "total_rows": total,
        "valid_rows": valid,
        "empty_rows": empty,
        "duplicate_email_rows": dup_email_rows,
        "duplicate_company_rows": dup_company_rows,
        "missing_website_rows": missing_website_rows,
        "invalid_email_rows": [v.row_number for v in validations if v.email_invalid],
        "issues": [{"row": i.row, "code": i.code, "message": i.message} for i in issues],
        "statistics": {
            "total_rows": total,
            "valid_rows": valid,
            "empty_rows": empty,
            "invalid_email_rows": invalid_email,
            "duplicate_email_rows": len(dup_email_rows),
            "duplicate_company_rows": len(dup_company_rows),
            "missing_website_rows": len(missing_website_rows),
        },
    }


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------


def import_rows(db, campaign_id: int, parsed: ParsedSheet, mapping: dict[str, str | None],
                selected_rows: list[int] | None, skip_duplicates: bool = True) -> dict[str, Any]:
    """Persist validated rows as Contact records. Never silently drops a row."""
    from app.models.contact import Contact  # local import avoids cycles

    validations = {v.row_number: v for v in validate_rows(parsed, mapping)}
    report = {
        "campaign_id": campaign_id,
        "imported": 0,
        "skipped_empty": 0,
        "skipped_invalid_email": 0,
        "skipped_duplicate_email": 0,
        "skipped_duplicate_company": 0,
        "skipped_unselected": 0,
        "contacts": [],
        "issues": [],
    }

    existing_emails = {
        normalize_email(e) for e in (
            db.query(Contact.email).filter(Contact.campaign_id == campaign_id).all()
        )
        for e in [e[0]]
    }
    seen_emails: set[str] = set()
    seen_companies: set[str] = set()

    for row in parsed.rows:
        row_number = int(row["_row_number"])
        values = _mapped_values(row, mapping)
        validation = validations.get(row_number)

        if selected_rows is not None and row_number not in selected_rows:
            report["skipped_unselected"] += 1
            continue
        if validation is None or validation.is_empty:
            report["skipped_empty"] += 1
            report["issues"].append(
                {"row": row_number, "code": "empty_row", "message": "Row is empty and was skipped."}
            )
            continue
        if validation.email_invalid:
            # Keep the record (never silently discard) but mark it invalid.
            pass

        email = normalize_email(values.get("email"))
        company = _norm_company(values.get("company_name"))

        if email and email in seen_emails:
            report["skipped_duplicate_email"] += 1
            report["issues"].append(
                {"row": row_number, "code": "duplicate_email",
                 "message": f"Duplicate email '{email}' within the file."}
            )
            continue
        if email and skip_duplicates and email in existing_emails:
            report["skipped_duplicate_email"] += 1
            report["issues"].append(
                {"row": row_number, "code": "duplicate_email_existing",
                 "message": f"Email '{email}' already exists in this campaign."}
            )
            continue
        if company and skip_duplicates and company in seen_companies:
            report["skipped_duplicate_company"] += 1
            report["issues"].append(
                {"row": row_number, "code": "duplicate_company",
                 "message": f"Duplicate company '{company}' within the file."}
            )
            continue

        issue_codes = [i.code for i in (validation.issues if validation else [])]
        contact = Contact(
            campaign_id=campaign_id,
            source_row=row_number,
            company_name=str(values.get("company_name") or "").strip() or None,
            email=email,
            website=str(values.get("website") or "").strip() or None,
            industry=str(values.get("industry") or "").strip() or None,
            contact_person=str(values.get("contact_person") or "").strip() or None,
            country=str(values.get("country") or "").strip() or None,
            additional_info=str(values.get("additional_info") or "").strip() or None,
            email_valid=bool(validation and validation.email_valid),
            issues=",".join(issue_codes) or None,
            is_duplicate_email=bool(validation and validation.duplicate_email),
            is_duplicate_company=bool(validation and validation.duplicate_company),
            is_selected=True,
        )
        db.add(contact)
        db.flush()
        report["contacts"].append(contact.id)
        report["imported"] += 1
        if email:
            seen_emails.add(email)
        if company:
            seen_companies.add(company)

    db.commit()
    return report
