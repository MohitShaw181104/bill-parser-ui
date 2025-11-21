"""
Excel Generator Module
Converts parsed document data into formatted Excel files for multiple document types:
- Bills and invoices
- Handwritten paragraphs and text
- Handwritten tables and structured data
- Old scanned documents
- Forms and structured records
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from typing import Dict, Any, List
from datetime import datetime


class ExcelGenerator:
    """Class to generate formatted Excel files from parsed document data"""
    
    def __init__(self):
        """Initialize Excel Generator"""
        self.thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        self.medium_border = Border(
            left=Side(style='medium'),
            right=Side(style='medium'),
            top=Side(style='medium'),
            bottom=Side(style='medium')
        )
    
    def create_document_excel(self, document_data: Dict[str, Any], output_path: str, doc_type: str = "auto") -> bool:
        """
        Create formatted Excel file from any document type
        
        Args:
            document_data (Dict[str, Any]): Parsed document data
            output_path (str): Path where Excel file will be saved
            doc_type (str): Type of document
            
        Returns:
            bool: True if successful, False otherwise
        """
        detected_type = document_data.get('document_type', doc_type)
        
        if detected_type == "bill_invoice" or detected_type == "auto":
            return self.create_bill_excel(document_data, output_path)
        elif detected_type == "handwritten_paragraph":
            return self.create_paragraph_excel(document_data, output_path)
        elif detected_type == "handwritten_table":
            return self.create_table_excel(document_data, output_path)
        elif detected_type == "handwritten_notes":
            return self.create_notes_excel(document_data, output_path)
        elif detected_type == "old_document":
            return self.create_old_document_excel(document_data, output_path)
        else:
            return self.create_bill_excel(document_data, output_path)
    
    def create_paragraph_excel(self, paragraph_data: Dict[str, Any], output_path: str) -> bool:
        """
        Create Excel file from handwritten paragraph data
        
        Args:
            paragraph_data (Dict[str, Any]): Extracted paragraph data
            output_path (str): Path where Excel file will be saved
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Extracted Text"
            
            # Set column widths
            ws.column_dimensions['A'].width = 120
            
            row = 1
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=12)
            
            # Title
            ws.merge_cells(f'A{row}:A{row}')
            title_cell = ws[f'A{row}']
            title_cell.value = "HANDWRITTEN PARAGRAPH EXTRACTION"
            title_cell.font = Font(bold=True, size=14)
            title_cell.alignment = Alignment(horizontal='center', vertical='center')
            title_cell.fill = header_fill
            row += 2
            
            # Metadata
            row = self._add_section(ws, row, "DOCUMENT METADATA", header_fill, header_font)
            metadata = paragraph_data.get('metadata', {})
            row = self._add_key_value_rows(ws, row, {
                'Total Paragraphs': metadata.get('total_paragraphs', ''),
                'Total Word Count': metadata.get('total_word_count', ''),
                'Detected Language': metadata.get('detected_language', ''),
                'Text Quality': metadata.get('text_quality', ''),
                'Writing Style': metadata.get('writing_style', '')
            })
            row += 1
            
            # Raw Text Section
            row = self._add_section(ws, row, "FULL TEXT CONTENT", header_fill, header_font)
            raw_text = paragraph_data.get('raw_text', '')
            ws.merge_cells(f'A{row}:A{row+10}')
            text_cell = ws[f'A{row}']
            text_cell.value = raw_text
            text_cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
            text_cell.border = self.thin_border
            row += 12
            
            # Paragraphs Section
            paragraphs = paragraph_data.get('paragraphs', [])
            if paragraphs:
                row = self._add_section(ws, row, "INDIVIDUAL PARAGRAPHS", header_fill, header_font)
                
                for para in paragraphs:
                    para_num = para.get('paragraph_number', '?')
                    para_text = para.get('text', '')
                    word_count = para.get('word_count', 0)
                    
                    ws[f'A{row}'] = f"Paragraph {para_num} (Words: {word_count})"
                    ws[f'A{row}'].font = Font(bold=True, size=11)
                    ws[f'A{row}'].fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")
                    row += 1
                    
                    ws.merge_cells(f'A{row}:A{row+3}')
                    para_cell = ws[f'A{row}']
                    para_cell.value = para_text
                    para_cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
                    para_cell.border = self.thin_border
                    row += 5
            
            # Extracted Elements
            elements = paragraph_data.get('extracted_elements', {})
            if any(elements.values()):
                row = self._add_section(ws, row, "EXTRACTED ELEMENTS", header_fill, header_font)
                
                if elements.get('dates'):
                    ws[f'A{row}'] = 'Dates'
                    ws[f'A{row}'].font = Font(bold=True)
                    row += 1
                    for date in elements['dates']:
                        ws[f'A{row}'] = date
                        row += 1
                    row += 1
                
                if elements.get('numbers'):
                    ws[f'A{row}'] = 'Important Numbers'
                    ws[f'A{row}'].font = Font(bold=True)
                    row += 1
                    for num in elements['numbers']:
                        ws[f'A{row}'] = num
                        row += 1
                    row += 1
                
                if elements.get('proper_nouns'):
                    ws[f'A{row}'] = 'Names & Places'
                    ws[f'A{row}'].font = Font(bold=True)
                    row += 1
                    for noun in elements['proper_nouns']:
                        ws[f'A{row}'] = noun
                        row += 1
            
            wb.save(output_path)
            return True
            
        except Exception as e:
            print(f"Error creating paragraph Excel file: {str(e)}")
            return False
    
    def create_table_excel(self, table_data: Dict[str, Any], output_path: str) -> bool:
        """
        Create Excel file from handwritten table data
        
        Args:
            table_data (Dict[str, Any]): Extracted table data
            output_path (str): Path where Excel file will be saved
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Extracted Table"
            
            row = 1
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=12)
            
            # Title
            ws.merge_cells(f'A{row}:D{row}')
            title_cell = ws[f'A{row}']
            title_cell.value = "HANDWRITTEN TABLE EXTRACTION"
            title_cell.font = Font(bold=True, size=14)
            title_cell.alignment = Alignment(horizontal='center', vertical='center')
            title_cell.fill = header_fill
            row += 2
            
            # Analysis Section
            row = self._add_section(ws, row, "TABLE ANALYSIS", header_fill, header_font)
            analysis = table_data.get('table_analysis', {})
            row = self._add_key_value_rows(ws, row, {
                'Has Headers': 'Yes' if analysis.get('has_headers') else 'No',
                'Detected Rows': analysis.get('detected_row_count', ''),
                'Detected Columns': analysis.get('detected_column_count', ''),
                'Table Quality': analysis.get('table_quality', ''),
                'Structure Clarity': analysis.get('structure_clarity', '')
            })
            row += 1
            
            # Data Quality Section
            quality = table_data.get('data_quality', {})
            if quality:
                row = self._add_section(ws, row, "DATA QUALITY", header_fill, header_font)
                row = self._add_key_value_rows(ws, row, {
                    'Completeness': quality.get('completeness', ''),
                    'Consistency': quality.get('consistency', '')
                })
                if quality.get('issues'):
                    ws[f'A{row}'] = 'Issues'
                    ws[f'A{row}'].font = Font(bold=True)
                    row += 1
                    for issue in quality['issues']:
                        ws[f'A{row}'] = issue
                        row += 1
                row += 1
            
            # Table Data
            row = self._add_section(ws, row, "TABLE DATA", header_fill, header_font)
            
            headers = table_data.get('headers', [])
            rows_data = table_data.get('rows', [])
            
            if headers:
                # Add headers
                for col, header in enumerate(headers, 1):
                    cell = ws.cell(row=row, column=col)
                    cell.value = header
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                    cell.border = self.thin_border
                    ws.column_dimensions[get_column_letter(col)].width = 20
                
                row += 1
            
            # Add data rows
            for data_row in rows_data:
                if isinstance(data_row, list):
                    for col, cell_value in enumerate(data_row, 1):
                        cell = ws.cell(row=row, column=col)
                        cell.value = cell_value
                        cell.border = self.thin_border
                        cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                elif isinstance(data_row, dict):
                    for col, (key, value) in enumerate(data_row.items(), 1):
                        cell = ws.cell(row=row, column=col)
                        cell.value = value
                        cell.border = self.thin_border
                        cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                
                row += 1
            
            wb.save(output_path)
            return True
            
        except Exception as e:
            print(f"Error creating table Excel file: {str(e)}")
            return False
    
    def create_notes_excel(self, notes_data: Dict[str, Any], output_path: str) -> bool:
        """
        Create Excel file from handwritten notes
        
        Args:
            notes_data (Dict[str, Any]): Extracted notes data
            output_path (str): Path where Excel file will be saved
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Handwritten Notes"
            
            ws.column_dimensions['A'].width = 100
            
            row = 1
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=12)
            
            # Title
            ws.merge_cells(f'A{row}:A{row}')
            title_cell = ws[f'A{row}']
            title_cell.value = "HANDWRITTEN NOTES EXTRACTION"
            title_cell.font = Font(bold=True, size=14)
            title_cell.alignment = Alignment(horizontal='center', vertical='center')
            title_cell.fill = header_fill
            row += 2
            
            # Structure Info
            row = self._add_section(ws, row, "NOTES STRUCTURE", header_fill, header_font)
            structure = notes_data.get('structure', {})
            row = self._add_key_value_rows(ws, row, {
                'Has Bullet Points': 'Yes' if structure.get('has_bullet_points') else 'No',
                'Has Numbering': 'Yes' if structure.get('has_numbering') else 'No',
                'Organization Level': structure.get('organization_level', '')
            })
            row += 1
            
            # Readability
            row = self._add_section(ws, row, "READABILITY", header_fill, header_font)
            readability = notes_data.get('readability', {})
            row = self._add_key_value_rows(ws, row, {
                'Handwriting Clarity': readability.get('handwriting_clarity', ''),
                'Text Density': readability.get('text_density', ''),
                'Legible Percentage': str(readability.get('legible_percentage', '')) + '%'
            })
            row += 1
            
            # Content Analysis
            content = notes_data.get('content_analysis', {})
            if content:
                row = self._add_section(ws, row, "CONTENT ANALYSIS", header_fill, header_font)
                
                if content.get('topics'):
                    ws[f'A{row}'] = 'Topics'
                    ws[f'A{row}'].font = Font(bold=True)
                    row += 1
                    for topic in content['topics']:
                        ws[f'A{row}'] = topic
                        row += 1
                    row += 1
                
                if content.get('key_points'):
                    ws[f'A{row}'] = 'Key Points'
                    ws[f'A{row}'].font = Font(bold=True)
                    row += 1
                    for point in content['key_points']:
                        ws[f'A{row}'] = point
                        row += 1
                    row += 1
            
            # Text Blocks
            text_blocks = notes_data.get('text_blocks', [])
            if text_blocks:
                row = self._add_section(ws, row, "EXTRACTED CONTENT", header_fill, header_font)
                
                for block in text_blocks:
                    block_num = block.get('block_number', '?')
                    block_type = block.get('type', 'note')
                    content = block.get('content', '')
                    
                    ws[f'A{row}'] = f"[{block_type.upper()}] Block {block_num}"
                    ws[f'A{row}'].font = Font(bold=True, size=11)
                    ws[f'A{row}'].fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")
                    row += 1
                    
                    ws.merge_cells(f'A{row}:A{row+2}')
                    content_cell = ws[f'A{row}']
                    content_cell.value = content
                    content_cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
                    content_cell.border = self.thin_border
                    row += 4
            
            wb.save(output_path)
            return True
            
        except Exception as e:
            print(f"Error creating notes Excel file: {str(e)}")
            return False
    
    def create_old_document_excel(self, doc_data: Dict[str, Any], output_path: str) -> bool:
        """
        Create Excel file from old scanned document
        
        Args:
            doc_data (Dict[str, Any]): Extracted document data
            output_path (str): Path where Excel file will be saved
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Old Document"
            
            ws.column_dimensions['A'].width = 100
            
            row = 1
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=12)
            
            # Title
            ws.merge_cells(f'A{row}:A{row}')
            title_cell = ws[f'A{row}']
            title_cell.value = "OLD/SCANNED DOCUMENT EXTRACTION"
            title_cell.font = Font(bold=True, size=14)
            title_cell.alignment = Alignment(horizontal='center', vertical='center')
            title_cell.fill = header_fill
            row += 2
            
            # Document Info
            row = self._add_section(ws, row, "DOCUMENT INFORMATION", header_fill, header_font)
            doc_info = doc_data.get('document_info', {})
            row = self._add_key_value_rows(ws, row, {
                'Document Type': doc_info.get('document_type', ''),
                'Estimated Date': doc_info.get('estimated_date', ''),
                'Author/Source': doc_info.get('author_or_source', ''),
                'Subject': doc_info.get('subject', '')
            })
            row += 1
            
            # Characteristics
            row = self._add_section(ws, row, "DOCUMENT CHARACTERISTICS", header_fill, header_font)
            characteristics = doc_data.get('document_characteristics', {})
            row = self._add_key_value_rows(ws, row, {
                'Estimated Age': characteristics.get('estimated_age', ''),
                'Document Condition': characteristics.get('document_condition', ''),
                'Readability': str(characteristics.get('readability_percentage', '')) + '%'
            })
            
            if characteristics.get('quality_issues'):
                ws[f'A{row}'] = 'Quality Issues'
                ws[f'A{row}'].font = Font(bold=True)
                row += 1
                for issue in characteristics['quality_issues']:
                    ws[f'A{row}'] = issue
                    row += 1
            row += 1
            
            # Content
            content = doc_data.get('content', {})
            row = self._add_section(ws, row, "EXTRACTED CONTENT", header_fill, header_font)
            
            extracted_text = content.get('extracted_text', '')
            ws.merge_cells(f'A{row}:A{row+10}')
            text_cell = ws[f'A{row}']
            text_cell.value = extracted_text
            text_cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
            text_cell.border = self.thin_border
            row += 12
            
            # Sections
            sections = content.get('structured_sections', [])
            if sections:
                row = self._add_section(ws, row, "DOCUMENT SECTIONS", header_fill, header_font)
                
                for section in sections:
                    sec_name = section.get('section_name', 'Unnamed Section')
                    sec_content = section.get('content', '')
                    confidence = section.get('confidence', 0)
                    
                    ws[f'A{row}'] = f"{sec_name} (Confidence: {confidence:.0%})"
                    ws[f'A{row}'].font = Font(bold=True, size=11)
                    ws[f'A{row}'].fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")
                    row += 1
                    
                    ws.merge_cells(f'A{row}:A{row+2}')
                    sec_cell = ws[f'A{row}']
                    sec_cell.value = sec_content
                    sec_cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
                    sec_cell.border = self.thin_border
                    row += 4
            
            # Recovery Recommendations
            if doc_data.get('recovery_recommendations'):
                row = self._add_section(ws, row, "RECOVERY RECOMMENDATIONS", header_fill, header_font)
                for rec in doc_data['recovery_recommendations']:
                    ws[f'A{row}'] = rec
                    row += 1
            
            wb.save(output_path)
            return True
            
        except Exception as e:
            print(f"Error creating old document Excel file: {str(e)}")
            return False
    
    def create_bill_excel(self, bill_data: Dict[str, Any], output_path: str) -> bool:
        """
        Create formatted Excel file from bill data
        
        Args:
            bill_data (Dict[str, Any]): Parsed bill data
            output_path (str): Path where Excel file will be saved
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Bill Details"
            
            # Set column widths
            ws.column_dimensions['A'].width = 20
            ws.column_dimensions['B'].width = 30
            ws.column_dimensions['C'].width = 30
            
            row = 1
            
            # Header styling
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=12)
            
            # Title
            ws.merge_cells(f'A{row}:C{row}')
            title_cell = ws[f'A{row}']
            title_cell.value = "BILL/INVOICE DETAILS"
            title_cell.font = Font(bold=True, size=14)
            title_cell.alignment = Alignment(horizontal='center', vertical='center')
            row += 1
            
            # Vendor Info Section
            row = self._add_section(ws, row, "VENDOR INFORMATION", header_fill, header_font)
            vendor_info = bill_data.get('vendor_info', {})
            row = self._add_key_value_rows(ws, row, {
                'Vendor Name': vendor_info.get('name', ''),
                'Address': vendor_info.get('address', ''),
                'Phone': vendor_info.get('phone', ''),
                'Email': vendor_info.get('email', ''),
                'Tax ID': vendor_info.get('tax_id', '')
            })
            
            # Customer Info Section
            row = self._add_section(ws, row, "CUSTOMER INFORMATION", header_fill, header_font)
            customer_info = bill_data.get('customer_info', {})
            row = self._add_key_value_rows(ws, row, {
                'Customer Name': customer_info.get('name', ''),
                'Address': customer_info.get('address', ''),
                'Phone': customer_info.get('phone', ''),
                'Email': customer_info.get('email', '')
            })
            
            # Bill Details Section
            row = self._add_section(ws, row, "BILL DETAILS", header_fill, header_font)
            bill_details = bill_data.get('bill_details', {})
            row = self._add_key_value_rows(ws, row, {
                'Bill Number': bill_details.get('bill_number', ''),
                'Bill Date': bill_details.get('bill_date', ''),
                'Due Date': bill_details.get('due_date', ''),
                'Billing Period': bill_details.get('bill_period', '')
            })
            
            # Line Items Section
            row = self._add_section(ws, row, "LINE ITEMS", header_fill, header_font)
            line_items = bill_data.get('line_items', [])
            
            if line_items:
                # Line items header
                headers = ['Item #', 'Description', 'Quantity', 'Unit Price', 'Total']
                for col, header in enumerate(headers, 1):
                    cell = ws.cell(row=row, column=col)
                    cell.value = header
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                    cell.border = self.thin_border
                
                row += 1
                
                # Line items data
                for item in line_items:
                    ws.cell(row=row, column=1).value = item.get('item_number', '')
                    ws.cell(row=row, column=2).value = item.get('description', '')
                    ws.cell(row=row, column=3).value = item.get('quantity', '')
                    ws.cell(row=row, column=4).value = item.get('unit_price', '')
                    ws.cell(row=row, column=5).value = item.get('total', '')
                    
                    for col in range(1, 6):
                        cell = ws.cell(row=row, column=col)
                        cell.border = self.thin_border
                        cell.alignment = Alignment(horizontal='left', vertical='center')
                    
                    row += 1
            
            row += 1
            
            # Summary Section
            row = self._add_section(ws, row, "SUMMARY", header_fill, header_font)
            summary = bill_data.get('summary', {})
            row = self._add_key_value_rows(ws, row, {
                'Subtotal': summary.get('subtotal', ''),
                'Tax Rate': summary.get('tax_rate', ''),
                'Tax Amount': summary.get('tax', ''),
                'Discount': summary.get('discount', ''),
                'Total Amount': summary.get('total_amount', ''),
                'Currency': summary.get('currency', '')
            })
            
            # Payment Info Section
            row = self._add_section(ws, row, "PAYMENT INFORMATION", header_fill, header_font)
            payment_info = bill_data.get('payment_info', {})
            row = self._add_key_value_rows(ws, row, {
                'Payment Method': payment_info.get('payment_method', ''),
                'Bank Details': payment_info.get('bank_details', ''),
                'Reference Number': payment_info.get('reference_number', '')
            })
            
            # Notes Section
            if bill_data.get('notes'):
                row = self._add_section(ws, row, "NOTES", header_fill, header_font)
                ws.merge_cells(f'A{row}:C{row}')
                notes_cell = ws[f'A{row}']
                notes_cell.value = bill_data.get('notes', '')
                notes_cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
                row += 1
            
            # Save the workbook
            wb.save(output_path)
            return True
            
        except Exception as e:
            print(f"Error creating Excel file: {str(e)}")
            return False
    
    def _add_section(self, ws, row: int, title: str, fill, font) -> int:
        """
        Add a section header to the worksheet
        
        Args:
            ws: Worksheet object
            row (int): Current row number
            title (str): Section title
            fill: PatternFill object
            font: Font object
            
        Returns:
            int: Updated row number
        """
        ws.merge_cells(f'A{row}:C{row}')
        section_cell = ws[f'A{row}']
        section_cell.value = title
        section_cell.font = font
        section_cell.fill = fill
        section_cell.alignment = Alignment(horizontal='left', vertical='center')
        return row + 1
    
    def _add_key_value_rows(self, ws, row: int, data: Dict[str, Any]) -> int:
        """
        Add key-value pair rows to the worksheet
        
        Args:
            ws: Worksheet object
            row (int): Current row number
            data (Dict[str, Any]): Key-value data to add
            
        Returns:
            int: Updated row number
        """
        for key, value in data.items():
            if value:  # Only add non-empty values
                ws[f'A{row}'] = key
                ws[f'B{row}'] = value
                
                ws[f'A{row}'].font = Font(bold=True)
                ws[f'A{row}'].border = self.thin_border
                ws[f'B{row}'].border = self.thin_border
                ws[f'B{row}'].alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                
                row += 1
        
        return row
    
    def create_summary_excel(self, bills_data: List[Dict[str, Any]], output_path: str) -> bool:
        """
        Create a summary Excel file from multiple bills
        
        Args:
            bills_data (List[Dict[str, Any]]): List of bill data dictionaries
            output_path (str): Path where Excel file will be saved
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Bills Summary"
            
            # Set column widths
            columns_width = [15, 20, 15, 15, 20, 15]
            for i, width in enumerate(columns_width, 1):
                ws.column_dimensions[get_column_letter(i)].width = width
            
            # Header
            headers = ['Bill Number', 'Vendor', 'Bill Date', 'Total Amount', 'Currency', 'Status']
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF")
            
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col)
                cell.value = header
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = self.thin_border
            
            # Data rows
            for row_idx, bill in enumerate(bills_data, 2):
                bill_details = bill.get('bill_details', {})
                vendor_info = bill.get('vendor_info', {})
                summary = bill.get('summary', {})
                
                ws.cell(row=row_idx, column=1).value = bill_details.get('bill_number', '')
                ws.cell(row=row_idx, column=2).value = vendor_info.get('name', '')
                ws.cell(row=row_idx, column=3).value = bill_details.get('bill_date', '')
                ws.cell(row=row_idx, column=4).value = summary.get('total_amount', '')
                ws.cell(row=row_idx, column=5).value = summary.get('currency', '')
                ws.cell(row=row_idx, column=6).value = 'Processed'
                
                for col in range(1, 7):
                    cell = ws.cell(row=row_idx, column=col)
                    cell.border = self.thin_border
                    cell.alignment = Alignment(horizontal='center', vertical='center')
            
            wb.save(output_path)
            return True
            
        except Exception as e:
            print(f"Error creating summary Excel file: {str(e)}")
            return False
