"""
Document Analyzer Module
Analyzes and classifies handwritten and scanned documents to detect document type
"""

import google.generativeai as genai
import json
from typing import Dict, List, Any
from enum import Enum
from PIL import Image


class DocumentType(Enum):
    """Enum for document types"""
    BILL_INVOICE = "bill_invoice"
    HANDWRITTEN_PARAGRAPH = "handwritten_paragraph"
    HANDWRITTEN_TABLE = "handwritten_table"
    HANDWRITTEN_NOTES = "handwritten_notes"
    OLD_DOCUMENT = "old_document"
    FORM = "form"
    MIXED = "mixed"
    UNKNOWN = "unknown"


class DocumentAnalyzer:
    """Analyzes documents to determine type and structure"""

    def __init__(self, api_key: str):
        """
        Initialize Document Analyzer with API key

        Args:
            api_key (str): Google Gemini API key
        """
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')

    def detect_document_type(self, image_path: str) -> Dict[str, Any]:
        """
        Detect the type and characteristics of a document

        Args:
            image_path (str): Path to the document image

        Returns:
            Dict[str, Any]: Document analysis results including type and metadata
        """
        try:
            image = Image.open(image_path)

            prompt = """
            Analyze this handwritten or scanned document and provide a detailed classification.
            
            Return JSON with the following structure:
            {
                "document_type": "one of: bill_invoice, handwritten_paragraph, handwritten_table, handwritten_notes, old_document, form, mixed, unknown",
                "confidence": 0.0-1.0,
                "document_characteristics": {
                    "is_handwritten": true/false,
                    "is_printed": true/false,
                    "is_scanned_old_document": true/false,
                    "quality": "poor/fair/good/excellent",
                    "text_density": "sparse/moderate/dense",
                    "contains_tables": true/false,
                    "contains_structured_data": true/false,
                    "contains_paragraphs": true/false,
                    "language": "detected language(s)"
                },
                "structure_analysis": {
                    "has_rows": true/false,
                    "has_columns": true/false,
                    "estimated_rows": number or null,
                    "estimated_columns": number or null,
                    "has_headers": true/false,
                    "layout_type": "tabular/columnar/free_form/mixed"
                },
                "content_summary": {
                    "estimated_word_count": number,
                    "has_numbers": true/false,
                    "has_currency_symbols": true/false,
                    "has_dates": true/false,
                    "dominant_content_type": "text/numerical/mixed"
                },
                "recommended_processing": [
                    "list of recommended processing steps"
                ],
                "extraction_strategy": "best approach to extract data from this document",
                "quality_issues": [
                    "list of any quality issues detected (blur, skew, fading, etc.)"
                ]
            }
            
            Be precise and accurate in your analysis. Focus on structural elements and content patterns.
            Return ONLY valid JSON, no additional text.
            """

            response = self.model.generate_content([prompt, image])
            response_text = response.text

            # Clean response if it contains markdown code blocks
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()

            analysis = json.loads(response_text)
            return analysis

        except json.JSONDecodeError as e:
            return {
                "error": "Failed to parse analysis response",
                "details": str(e),
                "document_type": DocumentType.UNKNOWN.value
            }
        except Exception as e:
            return {
                "error": "Failed to analyze document",
                "details": str(e),
                "document_type": DocumentType.UNKNOWN.value
            }

    def is_table_document(self, analysis: Dict[str, Any]) -> bool:
        """
        Check if document contains table data

        Args:
            analysis (Dict[str, Any]): Document analysis result

        Returns:
            bool: True if document contains tables
        """
        doc_type = analysis.get("document_type", "").lower()
        structure = analysis.get("structure_analysis", {})
        characteristics = analysis.get("document_characteristics", {})

        return (
            doc_type == DocumentType.HANDWRITTEN_TABLE.value or
            structure.get("has_rows") or
            structure.get("has_columns") or
            characteristics.get("contains_tables") or
            structure.get("layout_type") in ["tabular", "columnar"]
        )

    def is_paragraph_document(self, analysis: Dict[str, Any]) -> bool:
        """
        Check if document contains paragraph text

        Args:
            analysis (Dict[str, Any]): Document analysis result

        Returns:
            bool: True if document contains paragraphs
        """
        doc_type = analysis.get("document_type", "").lower()
        characteristics = analysis.get("document_characteristics", {})
        structure = analysis.get("structure_analysis", {})

        return (
            doc_type == DocumentType.HANDWRITTEN_PARAGRAPH.value or
            characteristics.get("contains_paragraphs") or
            structure.get("layout_type") == "free_form"
        )

    def is_handwritten_notes(self, analysis: Dict[str, Any]) -> bool:
        """
        Check if document is handwritten notes

        Args:
            analysis (Dict[str, Any]): Document analysis result

        Returns:
            bool: True if document is handwritten notes
        """
        doc_type = analysis.get("document_type", "").lower()
        characteristics = analysis.get("document_characteristics", {})

        return (
            doc_type == DocumentType.HANDWRITTEN_NOTES.value or
            (characteristics.get("is_handwritten") and 
             characteristics.get("text_density") == "sparse")
        )

    def is_old_document(self, analysis: Dict[str, Any]) -> bool:
        """
        Check if document is an old scanned document

        Args:
            analysis (Dict[str, Any]): Document analysis result

        Returns:
            bool: True if document is old/aged
        """
        doc_type = analysis.get("document_type", "").lower()
        characteristics = analysis.get("document_characteristics", {})

        return (
            doc_type == DocumentType.OLD_DOCUMENT.value or
            characteristics.get("is_scanned_old_document")
        )

    def suggest_extraction_method(self, analysis: Dict[str, Any]) -> str:
        """
        Suggest the best method to extract data from this document

        Args:
            analysis (Dict[str, Any]): Document analysis result

        Returns:
            str: Recommended extraction method
        """
        return analysis.get("extraction_strategy", "standard")

    def get_quality_assessment(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get quality assessment of the document

        Args:
            analysis (Dict[str, Any]): Document analysis result

        Returns:
            Dict[str, Any]: Quality metrics
        """
        characteristics = analysis.get("document_characteristics", {})
        issues = analysis.get("quality_issues", [])

        return {
            "quality": characteristics.get("quality", "unknown"),
            "issues": issues,
            "is_processable": len(issues) < 3 or characteristics.get("quality") in ["good", "excellent"]
        }
