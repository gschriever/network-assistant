import os
from pathlib import Path

SUPPORTED_EXTENSIONS = [".pdf", ".docx", ".pptx", ".txt", ".xlsx", ".xls"]
IGNORED_DIRS = {".venv", "__pycache__", ".git", ".idea", ".pytest_cache"}
IGNORED_FILES = {".DS_Store"}


def extract_text_from_pdf(path: Path) -> str:
    import pdfplumber

    with pdfplumber.open(path) as pdf:
        pages = [page.extract_text() or "" for page in pdf.pages]
    return "\n\n".join(pages).strip()


def extract_text_from_docx(path: Path) -> str:
    from docx import Document

    doc = Document(path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n\n".join(paragraphs).strip()


def extract_text_from_pptx(path: Path) -> str:
    from pptx import Presentation

    prs = Presentation(path)
    slides = []
    for slide in prs.slides:
        shapes = [shape.text for shape in slide.shapes if hasattr(shape, "text") and shape.text.strip()]
        if shapes:
            slides.append("\n".join(shapes))
    return "\n\n".join(slides).strip()


def extract_text_from_txt(path: Path) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read().strip()


def extract_text_from_excel(path: Path) -> str:
    """Extract text from Excel files (.xlsx and .xls).
    Tries to use pandas if available for broader compatibility, falls back to openpyxl for .xlsx.
    """
    try:
        import pandas as pd
    except Exception:
        pd = None

    if pd is not None:
        try:
            # Read all sheets
            sheets = pd.read_excel(path, sheet_name=None, dtype=str)
            parts = []
            for name, df in sheets.items():
                parts.append(f"Sheet: {name}")
                # Convert DataFrame to CSV-like string for readability
                parts.append(df.fillna("").to_csv(sep="\t", index=False))
            return "\n\n".join(parts).strip()
        except Exception:
            # Fallthrough to openpyxl for .xlsx
            pass

    # Fallback for .xlsx using openpyxl
    if path.suffix.lower() == ".xlsx":
        try:
            from openpyxl import load_workbook

            wb = load_workbook(filename=path, read_only=True, data_only=True)
            parts = []
            for sheet in wb.sheetnames:
                ws = wb[sheet]
                rows = []
                for row in ws.iter_rows(values_only=True):
                    row_vals = ["" if v is None else str(v) for v in row]
                    rows.append("\t".join(row_vals))
                if any(r.strip() for r in rows):
                    parts.append(f"Sheet: {sheet}")
                    parts.append("\n".join(rows))
            return "\n\n".join(parts).strip()
        except Exception:
            raise

    # If we reach here and couldn't parse, return empty string
    return ""


def extract_text_from_file(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return extract_text_from_pdf(path)
    if suffix == ".docx":
        return extract_text_from_docx(path)
    if suffix == ".pptx":
        return extract_text_from_pptx(path)
    if suffix == ".txt":
        return extract_text_from_txt(path)
    if suffix in (".xlsx", ".xls"):
        return extract_text_from_excel(path)
    raise ValueError(f"Unsupported extension: {suffix}")


def _is_ignored(path: Path, excluded_roots: set[Path]) -> bool:
    if any(part in IGNORED_DIRS for part in path.parts):
        return True
    if path.name in IGNORED_FILES or path.name.startswith("~$"):
        return True
    for excluded in excluded_roots:
        try:
            path.relative_to(excluded)
            return True
        except ValueError:
            pass
    return False


def extract_text_from_directory(source_dir: str, excluded_roots=None):
    root = Path(source_dir).expanduser().resolve()
    excluded_roots = excluded_roots or set()
    excluded_roots = {Path(p).expanduser().resolve() for p in excluded_roots}
    extracted = {}

    for path in root.rglob("*"):
        if _is_ignored(path, excluded_roots):
            continue
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            try:
                text = extract_text_from_file(path)
                relative = str(path.relative_to(root))
                extracted[relative] = {
                    "path": str(path),
                    "extension": path.suffix.lower(),
                    "text": text,
                }
                print(f"Extracted: {relative}")
            except Exception as exc:
                print(f"Failed to extract {path}: {exc}")

    return extracted


def save_extracted_text(extracted: dict, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    for relative, metadata in extracted.items():
        out_path = output_dir / (relative.replace(os.sep, "_") + ".txt")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(metadata["text"])
