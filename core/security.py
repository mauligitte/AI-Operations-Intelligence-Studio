"""Defensive in-memory upload validation for the public Streamlit app."""
from io import BytesIO
from pathlib import PurePosixPath
import zipfile

import pandas as pd
from openpyxl import load_workbook
from pypdf import PdfReader

MAX_UPLOAD_BYTES = 5 * 1024 * 1024
MAX_DATA_ROWS = 10_000
MAX_DATA_COLUMNS = 100
MAX_PDF_PAGES = 100
MAX_XLSX_UNCOMPRESSED_BYTES = 50 * 1024 * 1024
MAX_XLSX_ENTRIES = 1_000
MAX_XLSX_COMPRESSION_RATIO = 100


def _read_upload_bytes(uploaded_file, allowed_extensions):
    name = str(getattr(uploaded_file, "name", ""))
    suffix = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if suffix not in allowed_extensions:
        raise ValueError("Unsupported file type.")
    declared_size = getattr(uploaded_file, "size", None)
    if declared_size is not None and declared_size > MAX_UPLOAD_BYTES:
        raise ValueError("File exceeds the 5 MB upload limit.")
    data = uploaded_file.getvalue()
    if not data:
        raise ValueError("The uploaded file is empty.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise ValueError("File exceeds the 5 MB upload limit.")
    return suffix, data


def _validate_dataframe(df):
    if len(df.columns) > MAX_DATA_COLUMNS:
        raise ValueError(f"Files may contain at most {MAX_DATA_COLUMNS} columns.")
    if len(df) > MAX_DATA_ROWS:
        raise ValueError(f"Files may contain at most {MAX_DATA_ROWS:,} data rows.")
    return df


def read_uploaded_csv(uploaded_file):
    _, data = _read_upload_bytes(uploaded_file, {"csv"})
    try:
        df = pd.read_csv(BytesIO(data), nrows=MAX_DATA_ROWS + 1)
    except Exception as exc:
        raise ValueError("The CSV file could not be read. Check its format.") from exc
    return _validate_dataframe(df)


def _validate_xlsx_archive(data):
    try:
        with zipfile.ZipFile(BytesIO(data)) as archive:
            entries = archive.infolist()
            if len(entries) > MAX_XLSX_ENTRIES:
                raise ValueError("Excel file contains too many internal components.")
            total_size = sum(item.file_size for item in entries)
            if total_size > MAX_XLSX_UNCOMPRESSED_BYTES:
                raise ValueError("Excel file expands beyond the allowed size.")
            for item in entries:
                path = PurePosixPath(item.filename)
                if path.is_absolute() or ".." in path.parts:
                    raise ValueError("Excel file contains an invalid internal path.")
                if item.file_size > 0 and item.compress_size == 0:
                    raise ValueError("Excel file has an invalid compression structure.")
                if item.compress_size and item.file_size / item.compress_size > MAX_XLSX_COMPRESSION_RATIO:
                    raise ValueError("Excel file compression ratio is not permitted.")
    except zipfile.BadZipFile as exc:
        raise ValueError("The Excel file is invalid or damaged.") from exc


def read_uploaded_excel(uploaded_file):
    _, data = _read_upload_bytes(uploaded_file, {"xlsx"})
    _validate_xlsx_archive(data)
    try:
        workbook = load_workbook(BytesIO(data), read_only=True, data_only=True)
        try:
            if not workbook.worksheets:
                raise ValueError("The Excel file contains no worksheets.")
            sheet = workbook.worksheets[0]
            if sheet.max_row and sheet.max_row - 1 > MAX_DATA_ROWS:
                raise ValueError(f"Files may contain at most {MAX_DATA_ROWS:,} data rows.")
            if sheet.max_column and sheet.max_column > MAX_DATA_COLUMNS:
                raise ValueError(f"Files may contain at most {MAX_DATA_COLUMNS} columns.")
        finally:
            workbook.close()
        df = pd.read_excel(BytesIO(data), engine="openpyxl")
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("The Excel file could not be read. Check its format.") from exc
    return _validate_dataframe(df)


def read_uploaded_dataframe(uploaded_file):
    suffix = str(getattr(uploaded_file, "name", "")).rsplit(".", 1)[-1].lower()
    if suffix == "csv":
        return read_uploaded_csv(uploaded_file)
    if suffix == "xlsx":
        return read_uploaded_excel(uploaded_file)
    raise ValueError("Unsupported file type. Only CSV and XLSX files are supported here.")


def read_uploaded_pdf(uploaded_file):
    _, data = _read_upload_bytes(uploaded_file, {"pdf"})
    if not data.startswith(b"%PDF-"):
        raise ValueError("The uploaded file is not a valid PDF.")
    try:
        reader = PdfReader(BytesIO(data), strict=True)
        if reader.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")
        if len(reader.pages) > MAX_PDF_PAGES:
            raise ValueError(f"PDF files may contain at most {MAX_PDF_PAGES} pages.")
        return reader
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("The PDF file could not be read. Check its format.") from exc
