from io import BytesIO

import pandas as pd
import pytest

from core.security import (
    MAX_DATA_ROWS,
    MAX_UPLOAD_BYTES,
    read_uploaded_csv,
    read_uploaded_dataframe,
    read_uploaded_excel,
    read_uploaded_pdf,
)


class FakeUpload:
    def __init__(self, name, data):
        self.name = name
        self._data = data
        self.size = len(data)

    def getvalue(self):
        return self._data


def test_reads_valid_csv():
    upload = FakeUpload("sample.csv", b"name,value\nA,10\nB,20\n")
    frame = read_uploaded_csv(upload)
    assert frame.shape == (2, 2)
    assert frame.iloc[0]["name"] == "A"


def test_rejects_csv_over_row_limit():
    rows = ["name,value"] + [f"row{i},{i}" for i in range(MAX_DATA_ROWS + 1)]
    upload = FakeUpload("large.csv", ("\n".join(rows)).encode())
    with pytest.raises(ValueError, match="rows"):
        read_uploaded_csv(upload)


def test_rejects_empty_upload():
    with pytest.raises(ValueError, match="empty"):
        read_uploaded_csv(FakeUpload("empty.csv", b""))


def test_rejects_oversized_upload():
    with pytest.raises(ValueError, match="5 MB"):
        read_uploaded_csv(FakeUpload("large.csv", b"x" * (MAX_UPLOAD_BYTES + 1)))


def test_rejects_unsupported_extension():
    with pytest.raises(ValueError, match="Unsupported"):
        read_uploaded_dataframe(FakeUpload("data.xls", b"not really excel"))


def test_reads_valid_excel():
    buffer = BytesIO()
    pd.DataFrame({"name": ["A", "B"], "value": [10, 20]}).to_excel(
        buffer, index=False, engine="openpyxl"
    )
    frame = read_uploaded_excel(FakeUpload("sample.xlsx", buffer.getvalue()))
    assert frame.shape == (2, 2)
    assert frame.iloc[1]["value"] == 20


def test_rejects_invalid_pdf():
    with pytest.raises(ValueError, match="valid PDF"):
        read_uploaded_pdf(FakeUpload("fake.pdf", b"not a pdf"))
