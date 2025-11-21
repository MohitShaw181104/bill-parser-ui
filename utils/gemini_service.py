"""
Gemini Service Module
Handles comprehensive image parsing for multiple document types:
- Bills and invoices
- Handwritten paragraphs
- Handwritten tables and tabular data
- Handwritten notes
- Old scanned documents
- Forms
"""

import google.generativeai as genai
import json
import re
from typing import Dict, List, Any, Optional
from PIL import Image
import io
from utils.text_processor import TextProcessor


class GeminiService:
    """Service class for interacting with Google Gemini API with multi-document support"""
    
    def __init__(self, api_key: str):
        """
        Initialize Gemini Service with API key
        
        Args:
            api_key (str): Google Gemini API key
        """
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        self.text_processor = TextProcessor()
    
    def parse_document(self, image_path: str, document_type: str = "auto") -> Dict[str, Any]:
        """
        Parse any type of document based on detected or specified type
        
        Args:
            image_path (str): Path to the document image
            document_type (str): Type of document or "auto" for auto-detection
            
        Returns:
            Dict[str, Any]: Parsed document data
        """
        if document_type == "auto":
            return self.parse_bill_image(image_path)
        elif document_type == "handwritten_paragraph":
            return self.parse_handwritten_paragraph(image_path)
        elif document_type == "handwritten_table":
            return self.parse_handwritten_table(image_path)
        elif document_type == "handwritten_notes":
            return self.parse_handwritten_notes(image_path)
        elif document_type == "old_document":
            return self.parse_old_document(image_path)
        elif document_type == "bill_invoice":
            return self.parse_bill_image(image_path)
        else:
            return self.parse_bill_image(image_path)
    
    def parse_handwritten_paragraph(self, image_path: str) -> Dict[str, Any]:
        """
        Parse handwritten paragraphs and extract structured text
        
        Args:
            image_path (str): Path to the handwritten document
            
        Returns:
            Dict[str, Any]: Extracted paragraphs and metadata
        """
        try:
            image = Image.open(image_path)
            
            prompt = """
            Extract all handwritten text from this document. The document contains handwritten paragraphs.
            
            Return JSON with the following structure:
            {
                "document_type": "handwritten_paragraph",
                "raw_text": "complete extracted text from document",
                "paragraphs": [
                    {
                        "paragraph_number": 1,
                        "text": "paragraph text",
                        "word_count": number
                    }
                ],
                "metadata": {
                    "total_paragraphs": number,
                    "total_word_count": number,
                    "detected_language": "language",
                    "text_quality": "poor/fair/good/excellent",
                    "contains_numbers": true/false,
                    "contains_dates": true/false,
                    "estimated_date": "date if mentioned",
                    "writing_style": "description of writing style"
                },
                "extracted_elements": {
                    "dates": ["list of dates if any"],
                    "numbers": ["list of significant numbers if any"],
                    "proper_nouns": ["detected names, places, organizations"]
                },
                "notes": "any special observations about the document"
            }
            
            Clean and correct any OCR errors. Return ONLY valid JSON, no additional text.
            """
            
            response = self.model.generate_content([prompt, image])
            response_text = response.text
            
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            data = json.loads(response_text)
            
            # Post-process text
            if 'raw_text' in data:
                data['raw_text'] = self.text_processor.clean_handwritten_text(data['raw_text'])
            
            return data
            
        except Exception as e:
            return {
                "error": "Failed to parse handwritten paragraph",
                "details": str(e)
            }
    
    def parse_handwritten_table(self, image_path: str) -> Dict[str, Any]:
        """
        Parse handwritten tables with proper structure detection
        
        Args:
            image_path (str): Path to the handwritten table document
            
        Returns:
            Dict[str, Any]: Extracted table data with structure
        """
        try:
            image = Image.open(image_path)
            
            prompt = """
            Extract tabular data from this handwritten document. The document contains handwritten tables or structured columnar data.
            
            Return JSON with the following structure:
            {
                "document_type": "handwritten_table",
                "table_analysis": {
                    "has_headers": true/false,
                    "detected_column_count": number,
                    "detected_row_count": number,
                    "table_quality": "poor/fair/good/excellent",
                    "structure_clarity": "clear/moderate/unclear"
                },
                "headers": ["header 1", "header 2", ...] if detected,
                "rows": [
                    ["cell1", "cell2", ...],
                    ["cell1", "cell2", ...]
                ],
                "column_metadata": [
                    {
                        "column_index": 0,
                        "column_name": "header or Column 1",
                        "detected_type": "text/number/currency/date",
                        "is_numeric": true/false
                    }
                ],
                "data_quality": {
                    "completeness": "percentage of non-empty cells",
                    "consistency": "assessment of data consistency",
                    "issues": ["list of any data quality issues"]
                },
                "summary": {
                    "total_rows": number,
                    "total_columns": number,
                    "numerical_columns": [],
                    "text_columns": []
                },
                "notes": "any special observations about the table structure"
            }
            
            Ensure accurate column alignment and proper cell extraction.
            Return ONLY valid JSON, no additional text.
            """
            
            response = self.model.generate_content([prompt, image])
            response_text = response.text
            
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            data = json.loads(response_text)
            
            # Post-process table data
            if 'rows' in data:
                data['rows'] = [[cell.strip() if isinstance(cell, str) else cell for cell in row] 
                               for row in data['rows']]
            
            # Normalize table structure
            if 'rows' in data and 'headers' in data:
                data['normalized_table'] = self.text_processor.normalize_table_data({
                    'rows': [data.get('headers', [])] + data.get('rows', [])
                })
            
            return data
            
        except Exception as e:
            return {
                "error": "Failed to parse handwritten table",
                "details": str(e)
            }
    
    def parse_handwritten_notes(self, image_path: str) -> Dict[str, Any]:
        """
        Parse handwritten notes/sketches with OCR
        
        Args:
            image_path (str): Path to the handwritten notes document
            
        Returns:
            Dict[str, Any]: Extracted notes data
        """
        try:
            image = Image.open(image_path)
            
            prompt = """
            Extract text from these handwritten notes/sketches. Organize the content logically.
            
            Return JSON with the following structure:
            {
                "document_type": "handwritten_notes",
                "extracted_text": "complete text content",
                "text_blocks": [
                    {
                        "block_number": 1,
                        "content": "text block content",
                        "type": "heading/bullet_point/note/sketch_description"
                    }
                ],
                "structure": {
                    "has_bullet_points": true/false,
                    "has_numbering": true/false,
                    "has_headers": true/false,
                    "organization_level": "well_organized/somewhat_organized/disorganized"
                },
                "content_analysis": {
                    "topics": ["identified topics/themes"],
                    "key_points": ["main points or takeaways"],
                    "contains_sketches": true/false,
                    "sketch_descriptions": []
                },
                "readability": {
                    "handwriting_clarity": "poor/fair/good/excellent",
                    "text_density": "sparse/moderate/dense",
                    "legible_percentage": number
                },
                "notes": "any special observations"
            }
            
            Return ONLY valid JSON, no additional text.
            """
            
            response = self.model.generate_content([prompt, image])
            response_text = response.text
            
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            data = json.loads(response_text)
            
            # Clean extracted text
            if 'extracted_text' in data:
                data['extracted_text'] = self.text_processor.clean_handwritten_text(data['extracted_text'])
            
            return data
            
        except Exception as e:
            return {
                "error": "Failed to parse handwritten notes",
                "details": str(e)
            }
    
    def parse_old_document(self, image_path: str) -> Dict[str, Any]:
        """
        Parse old scanned documents with degraded quality
        
        Args:
            image_path (str): Path to the old document image
            
        Returns:
            Dict[str, Any]: Extracted document data with quality assessment
        """
        try:
            image = Image.open(image_path)
            
            prompt = """
            Extract content from this old/aged scanned document. Handle degraded quality, fading, and discoloration.
            
            Return JSON with the following structure:
            {
                "document_type": "old_document",
                "document_characteristics": {
                    "estimated_age": "time period if determinable",
                    "quality_issues": ["list of visible quality issues"],
                    "document_condition": "poor/fair/good",
                    "readability_percentage": number
                },
                "content": {
                    "extracted_text": "all readable text content",
                    "structured_sections": [
                        {
                            "section_name": "section title if available",
                            "content": "section content",
                            "confidence": 0.0-1.0
                        }
                    ]
                },
                "document_info": {
                    "document_type": "letter/form/certificate/ledger/record/other",
                    "estimated_date": "date if visible",
                    "author_or_source": "author/organization if visible",
                    "subject": "subject or topic of document"
                },
                "recovery_recommendations": [
                    "list of recommended processing steps to improve readability"
                ],
                "notes": "any important observations about the document"
            }
            
            Focus on maximum content recovery. Return ONLY valid JSON, no additional text.
            """
            
            response = self.model.generate_content([prompt, image])
            response_text = response.text
            
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            data = json.loads(response_text)
            
            # Clean extracted text
            if 'content' in data and 'extracted_text' in data['content']:
                data['content']['extracted_text'] = self.text_processor.clean_handwritten_text(
                    data['content']['extracted_text']
                )
            
            return data
            
        except Exception as e:
            return {
                "error": "Failed to parse old document",
                "details": str(e)
            }
    
    def parse_bill_image(self, image_path: str) -> Dict[str, Any]:
        """
        Parse a bill image and extract entities using Gemini Flash 2.0
        
        Args:
            image_path (str): Path to the bill image file
            
        Returns:
            Dict[str, Any]: Parsed bill data with entities
        """
        try:
            # Load and prepare image
            image = Image.open(image_path)
            
            # Create prompt for bill parsing
            prompt = """
            Please analyze this bill/invoice/document image and extract all relevant information.
            
            Extract and return the data in JSON format with the following structure:
            {
                "vendor_info": {
                    "name": "vendor name",
                    "address": "vendor address",
                    "phone": "phone number if available",
                    "email": "email if available",
                    "tax_id": "tax ID if available"
                },
                "customer_info": {
                    "name": "customer name",
                    "address": "customer address",
                    "phone": "phone number if available",
                    "email": "email if available"
                },
                "bill_details": {
                    "bill_number": "bill/invoice number",
                    "bill_date": "date of bill",
                    "due_date": "due date if available",
                    "bill_period": "billing period if applicable"
                },
                "line_items": [
                    {
                        "item_number": 1,
                        "description": "item description",
                        "quantity": "quantity",
                        "unit_price": "unit price",
                        "total": "line total"
                    }
                ],
                "summary": {
                    "subtotal": "subtotal amount",
                    "tax": "tax amount",
                    "tax_rate": "tax rate percentage",
                    "discount": "discount if applicable",
                    "total_amount": "final total amount",
                    "currency": "currency type"
                },
                "payment_info": {
                    "payment_method": "payment method if specified",
                    "bank_details": "bank details if available",
                    "reference_number": "reference number if available"
                },
                "notes": "any additional notes or terms and conditions"
            }
            
            Please fill in all available information from the image. If a field is not available, use null or empty string.
            Return ONLY valid JSON, no additional text.
            """
            
            # Send to Gemini
            response = self.model.generate_content([prompt, image])
            
            # Extract and parse response
            response_text = response.text
            
            # Clean up the response if it contains markdown code blocks
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            bill_data = json.loads(response_text)
            return bill_data
            
        except json.JSONDecodeError as e:
            return {
                "error": "Failed to parse JSON response from Gemini",
                "details": str(e)
            }
        except Exception as e:
            return {
                "error": "Failed to process image with Gemini API",
                "details": str(e)
            }
    
    def validate_bill_data(self, bill_data: Dict[str, Any]) -> tuple[bool, str]:
        """
        Validate extracted bill data
        
        Args:
            bill_data (Dict[str, Any]): Bill data to validate
            
        Returns:
            tuple[bool, str]: (is_valid, message)
        """
        if "error" in bill_data:
            return False, bill_data.get("error", "Unknown error")
        
        # Check for essential fields
        essential_fields = ["bill_details", "line_items", "summary"]
        missing_fields = [field for field in essential_fields if field not in bill_data or not bill_data[field]]
        
        if missing_fields:
            return False, f"Missing essential fields: {', '.join(missing_fields)}"
        
        return True, "Bill data is valid"
    
    def extract_numeric_value(self, value: str) -> float:
        """
        Extract numeric value from string (removes currency symbols, etc.)
        
        Args:
            value (str): String value containing number
            
        Returns:
            float: Extracted numeric value
        """
        if not value:
            return 0.0
        
        # Remove common currency symbols and whitespace
        value = str(value).replace('$', '').replace('€', '').replace('₹', '').strip()
        
        # Extract number
        match = re.search(r'[\d,]+\.?\d*', value)
        if match:
            return float(match.group().replace(',', ''))
        
        return 0.0
