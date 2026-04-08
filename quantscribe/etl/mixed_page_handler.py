"""
Mixed page handler.

Handles pages classified as MIXED — containing BOTH narrative text
and tables on the same page. This is the most common and dangerous
page type in Indian annual reports.

Strategy:
1. Get table bounding boxes from pdfplumber.
2. Extract tables within those bounding boxes.
3. Extract text blocks OUTSIDE table regions via PyMuPDF.
4. Return both as separate content streams for the chunker.
"""

from __future__ import annotations

from typing import Optional

import fitz  # PyMuPDF

from quantscribe.etl.pdf_parser import extract_tables, extract_table_bboxes
from quantscribe.etl.text_cleaner import strip_unicode_garbage
from quantscribe.logging_config import get_logger
