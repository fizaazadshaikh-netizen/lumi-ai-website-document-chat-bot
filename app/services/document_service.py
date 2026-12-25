import csv
from pathlib import Path

import pandas as pd
from docx import Document as WordDocument
from pypdf import PdfReader


SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt",
    ".md",
    ".csv",
    ".xlsx"
}


def extract_text(file_path: str, extension: str) -> str:
    path = Path(file_path)

    if extension == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    if extension == ".docx":
        document = WordDocument(str(path))
        return "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

    if extension in {".txt", ".md"}:
        return path.read_text(
            encoding="utf-8",
            errors="replace"
        )

    if extension == ".csv":
        with path.open(
            "r",
            encoding="utf-8-sig",
            errors="replace",
            newline=""
        ) as file:
            return "\n".join(
                ", ".join(row)
                for row in csv.reader(file)
            )

    if extension == ".xlsx":
        sheets = pd.read_excel(
            path,
            sheet_name=None,
            dtype=str
        )

        return "\n".join(
            f"Sheet: {sheet_name}\n{data.fillna('').to_string(index=False)}"
            for sheet_name, data in sheets.items()
        )

    raise ValueError("Unsupported file format")