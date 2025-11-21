"""
Text Processor Module
Handles text extraction, cleaning, and structuring from handwritten and scanned documents
"""

import re
from typing import List, Dict, Any, Tuple
import json


class TextProcessor:
    """Processes and structures extracted text from documents"""

    def __init__(self):
        """Initialize Text Processor"""
        pass

    @staticmethod
    def clean_handwritten_text(text: str) -> str:
        """
        Clean extracted handwritten text

        Args:
            text (str): Raw extracted text

        Returns:
            str: Cleaned text
        """
        if not text:
            return ""

        # Remove extra whitespace while preserving intentional line breaks
        lines = text.split('\n')
        cleaned_lines = [line.strip() for line in lines if line.strip()]
        
        # Remove duplicate spaces
        text = '\n'.join(cleaned_lines)
        text = re.sub(r'  +', ' ', text)
        
        # Fix common OCR errors
        text = TextProcessor._fix_ocr_errors(text)
        
        return text

    @staticmethod
    def _fix_ocr_errors(text: str) -> str:
        """
        Fix common OCR/handwriting recognition errors

        Args:
            text (str): Text with potential OCR errors

        Returns:
            str: Text with corrected errors
        """
        # Common replacements
        replacements = {
            r'\bO\b': '0',  # O -> 0 (in context)
            r'\bl\b': '1',  # l -> 1 (in context)
            r'\bS\b': '5',  # S -> 5 (in context, if followed by numbers)
            r'rn': 'm',     # rn -> m (common OCR error)
            r'\s+,': ',',   # Remove space before comma
            r'\s+\.': '.',  # Remove space before period
        }
        
        for pattern, replacement in replacements.items():
            text = re.sub(pattern, replacement, text)
        
        return text

    @staticmethod
    def extract_table_structure(text: str) -> Dict[str, Any]:
        """
        Extract table structure from raw text

        Args:
            text (str): Raw text with table data

        Returns:
            Dict[str, Any]: Structured table data
        """
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        if not lines:
            return {"rows": [], "estimated_columns": 0}

        # Try to identify columns by consistent spacing or separators
        rows = []
        for line in lines:
            # Split by multiple spaces or common separators
            cells = re.split(r'\s{2,}|\t', line)
            cells = [cell.strip() for cell in cells if cell.strip()]
            rows.append(cells)

        # Find maximum number of columns
        max_columns = max([len(row) for row in rows]) if rows else 0

        # Pad rows to have same number of columns
        for row in rows:
            while len(row) < max_columns:
                row.append("")

        return {
            "rows": rows,
            "estimated_columns": max_columns,
            "estimated_rows": len(rows)
        }

    @staticmethod
    def extract_paragraphs(text: str) -> List[str]:
        """
        Extract paragraphs from text

        Args:
            text (str): Raw text with multiple paragraphs

        Returns:
            List[str]: List of paragraphs
        """
        # Split by double newlines or significant spacing
        paragraphs = re.split(r'\n\s*\n', text)
        
        # Clean and filter
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        
        # Join lines within paragraphs
        cleaned_paragraphs = []
        for para in paragraphs:
            # Replace single newlines with spaces (join broken lines)
            cleaned_para = ' '.join(para.split('\n'))
            cleaned_paragraphs.append(cleaned_para)
        
        return cleaned_paragraphs

    @staticmethod
    def extract_dates(text: str) -> List[str]:
        """
        Extract dates from text

        Args:
            text (str): Text containing dates

        Returns:
            List[str]: List of extracted dates
        """
        date_patterns = [
            r'\d{1,2}[-/]\d{1,2}[-/]\d{2,4}',  # DD-MM-YYYY or MM-DD-YYYY
            r'\d{4}[-/]\d{1,2}[-/]\d{1,2}',    # YYYY-MM-DD
            r'\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4}',
            r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}',
        ]
        
        dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            dates.extend(matches)
        
        return list(set(dates))  # Remove duplicates

    @staticmethod
    def extract_numbers(text: str) -> List[str]:
        """
        Extract numbers and amounts from text

        Args:
            text (str): Text containing numbers

        Returns:
            List[str]: List of extracted numbers
        """
        # Match numbers with optional currency symbols, commas, decimals
        pattern = r'[\$€₹¥]?\s*[\d,]+\.?\d*|[\d,]+\.?\d*\s*[\$€₹¥]?'
        numbers = re.findall(pattern, text)
        
        # Clean and return
        return [num.strip() for num in numbers if num.strip()]

    @staticmethod
    def extract_currency_amounts(text: str) -> List[Dict[str, str]]:
        """
        Extract currency amounts from text

        Args:
            text (str): Text containing currency amounts

        Returns:
            List[Dict[str, str]]: List of {amount, currency} dictionaries
        """
        # Pattern for currency and amount
        pattern = r'([\$€₹¥£])\s*([\d,]+\.?\d*)|(\d[\d,]*\.?\d*)\s*([\$€₹¥£])'
        
        matches = re.findall(pattern, text)
        amounts = []
        
        for match in matches:
            if match[0]:  # Currency before amount
                currency = match[0]
                amount = match[1].replace(',', '')
            else:  # Currency after amount
                amount = match[2].replace(',', '')
                currency = match[3]
            
            amounts.append({
                'amount': amount,
                'currency': currency
            })
        
        return amounts

    @staticmethod
    def structure_columnar_data(text: str, num_columns: int = None) -> List[Dict[str, str]]:
        """
        Structure columnar handwritten data

        Args:
            text (str): Raw columnar text
            num_columns (int): Expected number of columns (auto-detect if None)

        Returns:
            List[Dict[str, str]]: List of dictionaries with column data
        """
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        if not lines:
            return []

        # Try to detect number of columns from first line
        first_line_cells = re.split(r'\s{2,}|\t', lines[0])
        detected_columns = len([c for c in first_line_cells if c.strip()])
        
        if num_columns is None:
            num_columns = detected_columns

        # Extract data rows
        data_rows = []
        for line in lines:
            cells = re.split(r'\s{2,}|\t', line)
            cells = [cell.strip() for cell in cells if cell.strip()]
            
            # Pad or truncate to match column count
            while len(cells) < num_columns:
                cells.append("")
            cells = cells[:num_columns]
            
            # Create dictionary (use indices as keys if no headers)
            row_dict = {f'column_{i}': cell for i, cell in enumerate(cells)}
            data_rows.append(row_dict)

        return data_rows

    @staticmethod
    def detect_table_headers(rows: List[List[str]]) -> Tuple[bool, List[str]]:
        """
        Detect if first row contains table headers

        Args:
            rows (List[List[str]]): Table rows

        Returns:
            Tuple[bool, List[str]]: (has_headers, header_list)
        """
        if not rows or len(rows) < 2:
            return False, []

        first_row = rows[0]
        
        # Check if first row looks like headers (typically shorter text, no numbers)
        indicators = [
            not any(char.isdigit() for cell in first_row for char in cell),
            all(len(cell.split()) <= 3 for cell in first_row),  # Usually short
            any(cell for cell in first_row),  # Has content
        ]
        
        if sum(indicators) >= 2:
            return True, first_row
        
        return False, []

    @staticmethod
    def normalize_table_data(table_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize table data for export

        Args:
            table_data (Dict[str, Any]): Raw table data

        Returns:
            Dict[str, Any]: Normalized table data
        """
        rows = table_data.get('rows', [])
        
        if not rows:
            return table_data

        # Detect headers
        has_headers, headers = TextProcessor.detect_table_headers(rows)
        
        if has_headers:
            data_rows = rows[1:]
        else:
            data_rows = rows
            headers = [f'Column {i+1}' for i in range(len(rows[0]))]

        return {
            "headers": headers,
            "rows": data_rows,
            "has_headers": has_headers,
            "row_count": len(data_rows),
            "column_count": len(headers)
        }

    @staticmethod
    def validate_text_quality(text: str) -> Dict[str, Any]:
        """
        Validate quality of extracted text

        Args:
            text (str): Extracted text

        Returns:
            Dict[str, Any]: Quality metrics
        """
        if not text:
            return {
                "quality": "poor",
                "text_length": 0,
                "has_content": False
            }

        # Calculate metrics
        lines = text.split('\n')
        words = text.split()
        unique_words = len(set(words))
        
        # Check for common issues
        has_excessive_spaces = '  ' in text
        has_mixed_languages = bool(re.search(r'[\u4e00-\u9fff]|[\u0900-\u097f]', text))  # CJK or Devanagari
        
        # Quality score
        quality_score = min(100, len(text) / 10)  # Rough estimation
        
        if quality_score > 70:
            quality = "good"
        elif quality_score > 40:
            quality = "fair"
        else:
            quality = "poor"

        return {
            "quality": quality,
            "quality_score": quality_score,
            "text_length": len(text),
            "word_count": len(words),
            "unique_words": unique_words,
            "line_count": len(lines),
            "has_excessive_spaces": has_excessive_spaces,
            "has_mixed_languages": has_mixed_languages,
            "issues": [issue for issue in [
                "Excessive whitespace detected" if has_excessive_spaces else None,
                "Mixed language content detected" if has_mixed_languages else None,
            ] if issue]
        }
