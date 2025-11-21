"""
Image Processor Module
Converts recognized document data into digital images with extracted text
positioned accurately based on detection results - creates OUTPUT images
and reconstructed text/table images on white background
"""

from PIL import Image, ImageDraw, ImageFont
import os
from typing import Dict, Any, Tuple, List, Optional
from io import BytesIO
import json


class ImageProcessor:
    """Processes and generates output digital images from document recognition data"""

    def __init__(self):
        """Initialize Image Processor"""
        self.font_size = 11
        self.small_font_size = 9
        self.text_color = (0, 0, 0)  # Black text
        self.highlight_color = (173, 216, 230, 100)  # Light blue highlight
        self.border_color = (255, 0, 0, 200)  # Red border for recognized areas
        self.success_color = (0, 150, 0, 150)  # Green for confirmed text
        self.bg_color = (255, 255, 255, 200)  # White background for text
        self.white_bg = (255, 255, 255)  # Pure white for reconstructed images
        self.black_text = (0, 0, 0)  # Black text color

    def generate_digital_image(
        self,
        original_image_path: str,
        document_data: Dict[str, Any],
        doc_type: str,
        include_annotations: bool = True
    ) -> Tuple[Image.Image, str]:
        """
        Generate OUTPUT digital image with recognized text overlaid and positioned
        
        Args:
            original_image_path (str): Path to original document image
            document_data (Dict[str, Any]): Recognized document data with extracted info
            doc_type (str): Type of document
            include_annotations (bool): Whether to include visual annotations
            
        Returns:
            Tuple[Image.Image, str]: Generated OUTPUT image and format info
        """
        try:
            # Open original image as base
            original_image = Image.open(original_image_path)
            
            # Create output image (will be filled with recognized data)
            output_image = original_image.copy().convert('RGBA')
            
            # Route to appropriate handler based on document type
            if doc_type == "bill_invoice":
                return self._process_bill_image(output_image, document_data, include_annotations)
            elif doc_type == "handwritten_table":
                return self._process_table_image(output_image, document_data, include_annotations)
            elif doc_type == "handwritten_paragraph":
                return self._process_paragraph_image(output_image, document_data, include_annotations)
            elif doc_type == "handwritten_notes":
                return self._process_notes_image(output_image, document_data, include_annotations)
            elif doc_type == "old_document":
                return self._process_old_document_image(output_image, document_data, include_annotations)
            else:
                # Default processing
                return output_image.convert('RGB'), "Digital Image"
                
        except Exception as e:
            raise Exception(f"Error generating digital image: {str(e)}")

    def generate_reconstructed_text_image(
        self,
        document_data: Dict[str, Any],
        page_width: int = 1200,
        page_height: int = 1600
    ) -> Image.Image:
        """
        Generate reconstructed text image on white background
        with extracted text in readable format
        
        Args:
            document_data (Dict[str, Any]): Paragraph/text data
            page_width (int): Width of output image
            page_height (int): Height of output image
            
        Returns:
            Image.Image: Reconstructed text image on white background
        """
        try:
            # Create white background image
            image = Image.new('RGB', (page_width, page_height), self.white_bg)
            draw = ImageDraw.Draw(image)
            
            raw_text = document_data.get('raw_text', '')
            
            # Try to load a better font, fall back to default
            try:
                font = ImageFont.truetype("arial.ttf", 12)
                title_font = ImageFont.truetype("arial.ttf", 16)
            except:
                font = ImageFont.load_default()
                title_font = font
            
            # Add title
            draw.text((40, 40), "RECONSTRUCTED TEXT DOCUMENT", fill=self.black_text, font=title_font)
            
            # Margins
            x_margin = 60
            y_margin = 100
            line_height = 25
            max_width = page_width - (2 * x_margin)
            
            y_position = y_margin
            
            # Wrap and write text
            if raw_text:
                words = raw_text.split()
                current_line = ""
                
                for word in words:
                    test_line = current_line + " " + word if current_line else word
                    
                    # Check if line fits
                    bbox = draw.textbbox((0, 0), test_line, font=font)
                    line_width = bbox[2] - bbox[0]
                    
                    if line_width > max_width:
                        # Draw current line and start new one
                        if current_line:
                            draw.text((x_margin, y_position), current_line, fill=self.black_text, font=font)
                            y_position += line_height
                        current_line = word
                    else:
                        current_line = test_line
                    
                    # Check if we're running out of space
                    if y_position > page_height - 100:
                        draw.text((x_margin, y_position), "[... text continues]", fill=(100, 100, 100), font=font)
                        break
                
                # Draw remaining text
                if current_line and y_position < page_height - 100:
                    draw.text((x_margin, y_position), current_line, fill=self.black_text, font=font)
            
            return image
            
        except Exception as e:
            raise Exception(f"Error generating reconstructed text image: {str(e)}")

    def generate_reconstructed_table_image(
        self,
        document_data: Dict[str, Any],
        page_width: int = 1200,
        page_height: int = 1600
    ) -> Image.Image:
        """
        Generate reconstructed table image on white background
        with proper table structure and formatting
        
        Args:
            document_data (Dict[str, Any]): Table data
            page_width (int): Width of output image
            page_height (int): Height of output image
            
        Returns:
            Image.Image: Reconstructed table image on white background
        """
        try:
            # Create white background image
            image = Image.new('RGB', (page_width, page_height), self.white_bg)
            draw = ImageDraw.Draw(image)
            
            headers = document_data.get('headers', [])
            rows = document_data.get('rows', [])
            
            # Try to load a better font
            try:
                font = ImageFont.truetype("arial.ttf", 11)
                title_font = ImageFont.truetype("arial.ttf", 16)
                header_font = ImageFont.truetype("arial.ttf", 12)
            except:
                font = ImageFont.load_default()
                title_font = font
                header_font = font
            
            # Add title
            draw.text((40, 30), "RECONSTRUCTED TABLE DOCUMENT", fill=self.black_text, font=title_font)
            
            x_start = 50
            y_start = 100
            col_width = (page_width - 100) // max(len(headers), 1)
            row_height = 35
            
            # Draw header row
            if headers:
                for col_idx, header in enumerate(headers):
                    x = x_start + (col_idx * col_width)
                    y = y_start
                    
                    # Draw cell border
                    draw.rectangle(
                        [(x, y), (x + col_width - 2, y + row_height)],
                        outline=(0, 0, 0),
                        width=2
                    )
                    
                    # Fill header with light gray
                    draw.rectangle(
                        [(x + 1, y + 1), (x + col_width - 3, y + row_height - 1)],
                        fill=(200, 200, 200)
                    )
                    
                    # Draw header text
                    header_text = str(header)[:20]  # Truncate long headers
                    draw.text((x + 10, y + 8), header_text, fill=self.black_text, font=header_font)
                
                y_start += row_height
            
            # Draw data rows
            row_count = 0
            for row in rows:
                if y_start > page_height - 50 or row_count > 40:  # Limit rows
                    draw.text((x_start, y_start), "[... more rows exist]", fill=(100, 100, 100), font=font)
                    break
                
                for col_idx, cell_value in enumerate(row if isinstance(row, list) else row.values()):
                    x = x_start + (col_idx * col_width)
                    y = y_start
                    
                    # Draw cell border
                    draw.rectangle(
                        [(x, y), (x + col_width - 2, y + row_height)],
                        outline=(100, 100, 100),
                        width=1
                    )
                    
                    # Draw cell text
                    cell_text = str(cell_value)[:20]  # Truncate long values
                    draw.text((x + 10, y + 8), cell_text, fill=self.black_text, font=font)
                
                y_start += row_height
                row_count += 1
            
            return image
            
        except Exception as e:
            raise Exception(f"Error generating reconstructed table image: {str(e)}")

    def _process_bill_image(
        self,
        image: Image.Image,
        document_data: Dict[str, Any],
        include_annotations: bool = True
    ) -> Tuple[Image.Image, str]:
        """
        Process bill/invoice - creates output image with all recognized data overlaid
        """
        overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        # Get bill details
        bill_details = document_data.get('bill_details', {})
        vendor_info = document_data.get('vendor_info', {})
        customer_info = document_data.get('customer_info', {})
        line_items = document_data.get('line_items', [])
        summary = document_data.get('summary', {})
        payment_info = document_data.get('payment_info', {})
        
        y_pos = 20
        x_pos = 20
        line_height = 25
        
        # Title
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 30)], 
                              fill=(0, 100, 200, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "📋 RECOGNIZED BILL DATA", 
                         fill=(255, 255, 255, 255))
        y_pos += 40
        
        # Bill Details Section
        section_color = (200, 220, 255, 120)
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 25)], 
                              fill=(100, 150, 220, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "BILL DETAILS", fill=(255, 255, 255, 255))
        y_pos += 35
        
        bill_info = [
            f"Bill #: {bill_details.get('bill_number', 'N/A')}",
            f"Date: {bill_details.get('bill_date', 'N/A')}",
            f"Due Date: {bill_details.get('due_date', 'N/A')}",
            f"Period: {bill_details.get('bill_period', 'N/A')}"
        ]
        
        for info in bill_info:
            overlay_draw.rectangle([(x_pos, y_pos - 3), (image.width - x_pos, y_pos + 18)], 
                                  fill=section_color)
            overlay_draw.text((x_pos + 10, y_pos), info, fill=(0, 0, 0, 255))
            y_pos += line_height
        
        y_pos += 10
        
        # Vendor Info Section
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 25)], 
                              fill=(150, 180, 0, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "VENDOR INFO", fill=(255, 255, 255, 255))
        y_pos += 35
        
        vendor_data = [
            f"Name: {vendor_info.get('name', 'N/A')}",
            f"Address: {vendor_info.get('address', 'N/A')}",
            f"Phone: {vendor_info.get('phone', 'N/A')}",
            f"Email: {vendor_info.get('email', 'N/A')}",
            f"Tax ID: {vendor_info.get('tax_id', 'N/A')}"
        ]
        
        for data in vendor_data:
            if y_pos > image.height - 50:
                break
            overlay_draw.rectangle([(x_pos, y_pos - 3), (image.width - x_pos, y_pos + 18)], 
                                  fill=(220, 240, 180, 100))
            overlay_draw.text((x_pos + 10, y_pos), data, fill=(0, 0, 0, 255))
            y_pos += line_height
        
        y_pos += 10
        
        # Customer Info Section
        if y_pos < image.height - 100:
            overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 25)], 
                                  fill=(0, 150, 150, 150))
            overlay_draw.text((x_pos + 10, y_pos + 5), "CUSTOMER INFO", fill=(255, 255, 255, 255))
            y_pos += 35
            
            customer_data = [
                f"Name: {customer_info.get('name', 'N/A')}",
                f"Address: {customer_info.get('address', 'N/A')}",
                f"Phone: {customer_info.get('phone', 'N/A')}",
                f"Email: {customer_info.get('email', 'N/A')}"
            ]
            
            for data in customer_data:
                if y_pos > image.height - 50:
                    break
                overlay_draw.rectangle([(x_pos, y_pos - 3), (image.width - x_pos, y_pos + 18)], 
                                      fill=(180, 220, 220, 100))
                overlay_draw.text((x_pos + 10, y_pos), data, fill=(0, 0, 0, 255))
                y_pos += line_height
        
        y_pos += 10
        
        # Summary Section
        if y_pos < image.height - 80:
            overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 25)], 
                                  fill=(255, 150, 0, 150))
            overlay_draw.text((x_pos + 10, y_pos + 5), "SUMMARY", fill=(255, 255, 255, 255))
            y_pos += 35
            
            summary_data = [
                f"Subtotal: {summary.get('subtotal', 'N/A')}",
                f"Tax: {summary.get('tax', 'N/A')} ({summary.get('tax_rate', 'N/A')})",
                f"Discount: {summary.get('discount', 'N/A')}",
                f"💰 TOTAL: {summary.get('currency', '$')} {summary.get('total_amount', 'N/A')}"
            ]
            
            for i, data in enumerate(summary_data):
                if y_pos > image.height - 30:
                    break
                # Highlight total amount
                if i == len(summary_data) - 1:
                    overlay_draw.rectangle([(x_pos, y_pos - 3), (image.width - x_pos, y_pos + 20)], 
                                          fill=(255, 200, 0, 180), outline=(255, 100, 0, 255), width=2)
                    overlay_draw.text((x_pos + 10, y_pos), data, fill=(0, 0, 0, 255))
                else:
                    overlay_draw.rectangle([(x_pos, y_pos - 3), (image.width - x_pos, y_pos + 18)], 
                                          fill=(255, 220, 180, 100))
                    overlay_draw.text((x_pos + 10, y_pos), data, fill=(0, 0, 0, 255))
                y_pos += line_height
        
        # Composite overlay
        image = Image.alpha_composite(image, overlay).convert('RGB')
        
        return image, "Digital Bill with Recognized Data"

    def _process_table_image(
        self,
        image: Image.Image,
        document_data: Dict[str, Any],
        include_annotations: bool = True
    ) -> Tuple[Image.Image, str]:
        """
        Process table - creates output image with table data displayed
        """
        overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        headers = document_data.get('headers', [])
        rows = document_data.get('rows', [])
        analysis = document_data.get('table_analysis', {})
        
        y_pos = 20
        x_pos = 20
        line_height = 22
        cell_width = (image.width - 40) // max(len(headers), 1) if headers else 100
        
        # Title Section
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 30)], 
                              fill=(0, 100, 0, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "📊 RECOGNIZED TABLE DATA", 
                         fill=(255, 255, 255, 255))
        y_pos += 40
        
        # Table Info
        info_text = f"Detected: {len(headers)} columns × {len(rows)} rows"
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 20)], 
                              fill=(200, 240, 200, 120))
        overlay_draw.text((x_pos + 10, y_pos + 2), info_text, fill=(0, 100, 0, 255))
        y_pos += 30
        
        # Draw Headers
        if headers and y_pos < image.height - 100:
            for idx, header in enumerate(headers):
                x = x_pos + (idx * cell_width)
                overlay_draw.rectangle([(x, y_pos), (x + cell_width - 5, y_pos + 20)], 
                                      fill=(100, 200, 100, 180), outline=(0, 100, 0, 255), width=1)
                overlay_draw.text((x + 5, y_pos + 3), str(header)[:15], fill=(255, 255, 255, 255))
            y_pos += 25
        
        # Draw Data Rows
        row_count = 0
        for row in rows:
            if y_pos > image.height - 30 or row_count > 15:  # Limit rows displayed
                break
            
            for idx, cell in enumerate(row if isinstance(row, list) else row.values()):
                x = x_pos + (idx * cell_width)
                overlay_draw.rectangle([(x, y_pos), (x + cell_width - 5, y_pos + 18)], 
                                      fill=(220, 240, 220, 120), outline=(0, 150, 0, 150), width=1)
                overlay_draw.text((x + 5, y_pos + 2), str(cell)[:15], fill=(0, 0, 0, 255))
            
            y_pos += 20
            row_count += 1
        
        if row_count < len(rows):
            overlay_draw.text((x_pos + 10, y_pos + 5), 
                             f"... and {len(rows) - row_count} more rows", 
                             fill=(100, 100, 100, 200))
        
        # Composite overlay
        image = Image.alpha_composite(image, overlay).convert('RGB')
        
        return image, "Digital Table with Recognized Data"

    def _process_paragraph_image(
        self,
        image: Image.Image,
        document_data: Dict[str, Any],
        include_annotations: bool = True
    ) -> Tuple[Image.Image, str]:
        """
        Process paragraph - creates output image with extracted text
        """
        overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        raw_text = document_data.get('raw_text', '')
        paragraphs = document_data.get('paragraphs', [])
        metadata = document_data.get('metadata', {})
        
        y_pos = 20
        x_pos = 20
        line_height = 20
        text_width = image.width - 40
        
        # Title
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 30)], 
                              fill=(0, 100, 200, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "📝 RECOGNIZED TEXT DATA", 
                         fill=(255, 255, 255, 255))
        y_pos += 40
        
        # Metadata
        metadata_text = f"Paragraphs: {metadata.get('total_paragraphs', 0)} | Words: {metadata.get('total_word_count', 0)} | Language: {metadata.get('detected_language', 'N/A')} | Quality: {metadata.get('text_quality', 'N/A')}"
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 20)], 
                              fill=(200, 220, 255, 120))
        overlay_draw.text((x_pos + 10, y_pos + 2), metadata_text, fill=(0, 0, 0, 255))
        y_pos += 30
        
        # Display extracted text
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 25)], 
                              fill=(100, 150, 220, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "EXTRACTED TEXT", fill=(255, 255, 255, 255))
        y_pos += 35
        
        # Wrap and display text
        if raw_text:
            words = raw_text.split()
            current_line = ""
            
            for word in words:
                test_line = current_line + " " + word if current_line else word
                
                if y_pos > image.height - 30:
                    overlay_draw.text((x_pos + 10, y_pos), "... (text continues)", 
                                     fill=(100, 100, 100, 200))
                    break
                
                if len(test_line) > 80:  # Approximate char limit
                    overlay_draw.rectangle([(x_pos, y_pos - 2), (image.width - x_pos, y_pos + 16)], 
                                          fill=(220, 240, 255, 100))
                    overlay_draw.text((x_pos + 10, y_pos), current_line, fill=(0, 0, 0, 255))
                    y_pos += line_height
                    current_line = word
                else:
                    current_line = test_line
            
            if current_line and y_pos < image.height - 30:
                overlay_draw.rectangle([(x_pos, y_pos - 2), (image.width - x_pos, y_pos + 16)], 
                                      fill=(220, 240, 255, 100))
                overlay_draw.text((x_pos + 10, y_pos), current_line, fill=(0, 0, 0, 255))
        
        # Composite overlay
        image = Image.alpha_composite(image, overlay).convert('RGB')
        
        return image, "Digital Paragraph with Recognized Text"

    def _process_notes_image(
        self,
        image: Image.Image,
        document_data: Dict[str, Any],
        include_annotations: bool = True
    ) -> Tuple[Image.Image, str]:
        """
        Process notes - creates output image with extracted content
        """
        overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        content_analysis = document_data.get('content_analysis', {})
        text_blocks = document_data.get('text_blocks', [])
        readability = document_data.get('readability', {})
        
        y_pos = 20
        x_pos = 20
        line_height = 20
        
        # Title
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 30)], 
                              fill=(100, 50, 150, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "📌 RECOGNIZED NOTES DATA", 
                         fill=(255, 255, 255, 255))
        y_pos += 40
        
        # Readability Info
        readability_text = f"Clarity: {readability.get('handwriting_clarity', 'N/A')} | Legibility: {readability.get('legible_percentage', 0)}%"
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 20)], 
                              fill=(200, 180, 255, 120))
        overlay_draw.text((x_pos + 10, y_pos + 2), readability_text, fill=(0, 0, 0, 255))
        y_pos += 30
        
        # Topics
        if content_analysis.get('topics'):
            overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 20)], 
                                  fill=(150, 100, 200, 150))
            overlay_draw.text((x_pos + 10, y_pos + 2), "TOPICS", fill=(255, 255, 255, 255))
            y_pos += 25
            
            topics_text = ", ".join(content_analysis['topics'][:5])
            overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 18)], 
                                  fill=(220, 200, 240, 100))
            overlay_draw.text((x_pos + 10, y_pos + 2), topics_text, fill=(0, 0, 0, 255))
            y_pos += 25
        
        # Key Points
        if content_analysis.get('key_points'):
            overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 20)], 
                                  fill=(150, 100, 200, 150))
            overlay_draw.text((x_pos + 10, y_pos + 2), "KEY POINTS", fill=(255, 255, 255, 255))
            y_pos += 25
            
            for point in content_analysis['key_points'][:5]:
                if y_pos > image.height - 30:
                    break
                overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 18)], 
                                      fill=(220, 200, 240, 100))
                overlay_draw.text((x_pos + 10, y_pos + 2), f"• {str(point)[:60]}", fill=(0, 0, 0, 255))
                y_pos += 20
        
        # Composite overlay
        image = Image.alpha_composite(image, overlay).convert('RGB')
        
        return image, "Digital Notes with Recognized Content"

    def _process_old_document_image(
        self,
        image: Image.Image,
        document_data: Dict[str, Any],
        include_annotations: bool = True
    ) -> Tuple[Image.Image, str]:
        """
        Process old document - creates output image with extracted information
        """
        overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        doc_info = document_data.get('document_info', {})
        characteristics = document_data.get('document_characteristics', {})
        content = document_data.get('content', {})
        
        y_pos = 20
        x_pos = 20
        line_height = 20
        
        # Title
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 30)], 
                              fill=(139, 69, 19, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "📄 RECOGNIZED OLD DOCUMENT DATA", 
                         fill=(255, 255, 255, 255))
        y_pos += 40
        
        # Document Info Section
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 20)], 
                              fill=(180, 100, 50, 150))
        overlay_draw.text((x_pos + 10, y_pos + 2), "DOCUMENT INFO", fill=(255, 255, 255, 255))
        y_pos += 25
        
        doc_data = [
            f"Type: {doc_info.get('document_type', 'N/A')}",
            f"Date: {doc_info.get('estimated_date', 'N/A')}",
            f"Source: {doc_info.get('author_or_source', 'N/A')}",
            f"Subject: {doc_info.get('subject', 'N/A')}"
        ]
        
        for data in doc_data:
            if y_pos > image.height - 80:
                break
            overlay_draw.rectangle([(x_pos, y_pos - 2), (image.width - x_pos, y_pos + 16)], 
                                  fill=(220, 180, 140, 100))
            overlay_draw.text((x_pos + 10, y_pos), data, fill=(0, 0, 0, 255))
            y_pos += line_height
        
        y_pos += 10
        
        # Characteristics Section
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 20)], 
                              fill=(180, 100, 50, 150))
        overlay_draw.text((x_pos + 10, y_pos + 2), "DOCUMENT CONDITION", fill=(255, 255, 255, 255))
        y_pos += 25
        
        char_data = [
            f"Condition: {characteristics.get('document_condition', 'N/A')}",
            f"Age: {characteristics.get('estimated_age', 'N/A')}",
            f"Readability: {characteristics.get('readability_percentage', 0)}%"
        ]
        
        for data in char_data:
            if y_pos > image.height - 30:
                break
            overlay_draw.rectangle([(x_pos, y_pos - 2), (image.width - x_pos, y_pos + 16)], 
                                  fill=(220, 180, 140, 100))
            overlay_draw.text((x_pos + 10, y_pos), data, fill=(0, 0, 0, 255))
            y_pos += line_height
        
        # Composite overlay
        image = Image.alpha_composite(image, overlay).convert('RGB')
        
        return image, "Digital Old Document with Recognized Data"

    def save_image(
        self,
        image: Image.Image,
        output_path: str,
        format: str = 'PNG'
    ) -> bool:
        """
        Save image in specified format
        
        Args:
            image (Image.Image): Image to save
            output_path (str): Path where image will be saved
            format (str): Format to save in (PNG, JPG, BMP, GIF, etc.)
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            format = format.upper()
            
            if format == 'JPG':
                format = 'JPEG'
            
            # Convert to RGB if necessary for JPG
            if format == 'JPEG' and image.mode != 'RGB':
                image = image.convert('RGB')
            
            image.save(output_path, format=format)
            return True
            
        except Exception as e:
            raise Exception(f"Error saving image: {str(e)}")

    def get_image_bytes(
        self,
        image: Image.Image,
        format: str = 'PNG'
    ) -> bytes:
        """
        Get OUTPUT image as bytes in specified format
        
        Args:
            image (Image.Image): Image to convert
            format (str): Format to convert to
            
        Returns:
            bytes: Image data as bytes
        """
        try:
            format = format.upper()
            
            if format == 'JPG':
                format = 'JPEG'
            
            # Convert to RGB if necessary for JPG
            if format == 'JPEG' and image.mode != 'RGB':
                image = image.convert('RGB')
            
            img_io = BytesIO()
            image.save(img_io, format=format)
            img_io.seek(0)
            
            return img_io.getvalue()
            
        except Exception as e:
            raise Exception(f"Error converting image to bytes: {str(e)}")

    def generate_table_csv(
        self,
        document_data: Dict[str, Any]
    ) -> str:
        """
        Generate CSV from table data
        
        Args:
            document_data (Dict[str, Any]): Table data with headers and rows
            
        Returns:
            str: CSV formatted data
        """
        try:
            headers = document_data.get('headers', [])
            rows = document_data.get('rows', [])
            
            csv_lines = []
            
            # Add headers
            if headers:
                csv_lines.append(','.join([f'"{h}"' if ',' in str(h) else str(h) for h in headers]))
            
            # Add rows
            for row in rows:
                if isinstance(row, list):
                    csv_lines.append(','.join([f'"{c}"' if ',' in str(c) else str(c) for c in row]))
                elif isinstance(row, dict):
                    csv_lines.append(','.join([f'"{v}"' if ',' in str(v) else str(v) for v in row.values()]))
            
            return '\n'.join(csv_lines)
            
        except Exception as e:
            raise Exception(f"Error generating CSV: {str(e)}")

    def get_supported_formats(self, doc_type: str) -> List[str]:
        """
        Get supported export formats for document type
        
        Args:
            doc_type (str): Type of document
            
        Returns:
            List[str]: List of supported formats
        """
        # Table: ONLY CSV and XLSX - no image formats
        if doc_type == 'handwritten_table':
            return ['CSV', 'XLSX', 'TABLE_IMAGE']
        # Paragraph: Image formats + TXT (no XLSX)
        elif doc_type == 'handwritten_paragraph':
            return ['PNG', 'JPG', 'BMP', 'GIF', 'TXT', 'TEXT_IMAGE']
        # Notes: Image formats + TXT + JSON (no XLSX)
        elif doc_type == 'handwritten_notes':
            return ['PNG', 'JPG', 'BMP', 'GIF', 'TXT', 'JSON']
        # Bills: Image formats + PDF only (no CSV, XLSX)
        elif doc_type == 'bill_invoice':
            return ['PNG', 'JPG', 'BMP', 'GIF']
        # Old Documents: Image formats + PDF only (no CSV, XLSX)
        elif doc_type == 'old_document':
            return ['PNG', 'JPG', 'BMP', 'GIF']
        # Default: Image formats only
        else:
            return ['PNG', 'JPG', 'BMP', 'GIF']

    def generate_digital_image(
        self,
        original_image_path: str,
        document_data: Dict[str, Any],
        doc_type: str,
        include_annotations: bool = True
    ) -> Tuple[Image.Image, str]:
        """
        Generate OUTPUT digital image with recognized text overlaid and positioned
        
        Args:
            original_image_path (str): Path to original document image
            document_data (Dict[str, Any]): Recognized document data with extracted info
            doc_type (str): Type of document
            include_annotations (bool): Whether to include visual annotations
            
        Returns:
            Tuple[Image.Image, str]: Generated OUTPUT image and format info
        """
        try:
            # Open original image as base
            original_image = Image.open(original_image_path)
            
            # Create output image (will be filled with recognized data)
            output_image = original_image.copy().convert('RGBA')
            
            # Route to appropriate handler based on document type
            if doc_type == "bill_invoice":
                return self._process_bill_image(output_image, document_data, include_annotations)
            elif doc_type == "handwritten_table":
                return self._process_table_image(output_image, document_data, include_annotations)
            elif doc_type == "handwritten_paragraph":
                return self._process_paragraph_image(output_image, document_data, include_annotations)
            elif doc_type == "handwritten_notes":
                return self._process_notes_image(output_image, document_data, include_annotations)
            elif doc_type == "old_document":
                return self._process_old_document_image(output_image, document_data, include_annotations)
            else:
                # Default processing
                return output_image.convert('RGB'), "Digital Image"
                
        except Exception as e:
            raise Exception(f"Error generating digital image: {str(e)}")

    def _process_bill_image(
        self,
        image: Image.Image,
        document_data: Dict[str, Any],
        include_annotations: bool = True
    ) -> Tuple[Image.Image, str]:
        """
        Process bill/invoice - creates output image with all recognized data overlaid
        """
        overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        # Get bill details
        bill_details = document_data.get('bill_details', {})
        vendor_info = document_data.get('vendor_info', {})
        customer_info = document_data.get('customer_info', {})
        line_items = document_data.get('line_items', [])
        summary = document_data.get('summary', {})
        payment_info = document_data.get('payment_info', {})
        
        y_pos = 20
        x_pos = 20
        line_height = 25
        
        # Title
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 30)], 
                              fill=(0, 100, 200, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "📋 RECOGNIZED BILL DATA", 
                         fill=(255, 255, 255, 255))
        y_pos += 40
        
        # Bill Details Section
        section_color = (200, 220, 255, 120)
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 25)], 
                              fill=(100, 150, 220, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "BILL DETAILS", fill=(255, 255, 255, 255))
        y_pos += 35
        
        bill_info = [
            f"Bill #: {bill_details.get('bill_number', 'N/A')}",
            f"Date: {bill_details.get('bill_date', 'N/A')}",
            f"Due Date: {bill_details.get('due_date', 'N/A')}",
            f"Period: {bill_details.get('bill_period', 'N/A')}"
        ]
        
        for info in bill_info:
            overlay_draw.rectangle([(x_pos, y_pos - 3), (image.width - x_pos, y_pos + 18)], 
                                  fill=section_color)
            overlay_draw.text((x_pos + 10, y_pos), info, fill=(0, 0, 0, 255))
            y_pos += line_height
        
        y_pos += 10
        
        # Vendor Info Section
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 25)], 
                              fill=(150, 180, 0, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "VENDOR INFO", fill=(255, 255, 255, 255))
        y_pos += 35
        
        vendor_data = [
            f"Name: {vendor_info.get('name', 'N/A')}",
            f"Address: {vendor_info.get('address', 'N/A')}",
            f"Phone: {vendor_info.get('phone', 'N/A')}",
            f"Email: {vendor_info.get('email', 'N/A')}",
            f"Tax ID: {vendor_info.get('tax_id', 'N/A')}"
        ]
        
        for data in vendor_data:
            if y_pos > image.height - 50:
                break
            overlay_draw.rectangle([(x_pos, y_pos - 3), (image.width - x_pos, y_pos + 18)], 
                                  fill=(220, 240, 180, 100))
            overlay_draw.text((x_pos + 10, y_pos), data, fill=(0, 0, 0, 255))
            y_pos += line_height
        
        y_pos += 10
        
        # Customer Info Section
        if y_pos < image.height - 100:
            overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 25)], 
                                  fill=(0, 150, 150, 150))
            overlay_draw.text((x_pos + 10, y_pos + 5), "CUSTOMER INFO", fill=(255, 255, 255, 255))
            y_pos += 35
            
            customer_data = [
                f"Name: {customer_info.get('name', 'N/A')}",
                f"Address: {customer_info.get('address', 'N/A')}",
                f"Phone: {customer_info.get('phone', 'N/A')}",
                f"Email: {customer_info.get('email', 'N/A')}"
            ]
            
            for data in customer_data:
                if y_pos > image.height - 50:
                    break
                overlay_draw.rectangle([(x_pos, y_pos - 3), (image.width - x_pos, y_pos + 18)], 
                                      fill=(180, 220, 220, 100))
                overlay_draw.text((x_pos + 10, y_pos), data, fill=(0, 0, 0, 255))
                y_pos += line_height
        
        y_pos += 10
        
        # Summary Section
        if y_pos < image.height - 80:
            overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 25)], 
                                  fill=(255, 150, 0, 150))
            overlay_draw.text((x_pos + 10, y_pos + 5), "SUMMARY", fill=(255, 255, 255, 255))
            y_pos += 35
            
            summary_data = [
                f"Subtotal: {summary.get('subtotal', 'N/A')}",
                f"Tax: {summary.get('tax', 'N/A')} ({summary.get('tax_rate', 'N/A')})",
                f"Discount: {summary.get('discount', 'N/A')}",
                f"💰 TOTAL: {summary.get('currency', '$')} {summary.get('total_amount', 'N/A')}"
            ]
            
            for i, data in enumerate(summary_data):
                if y_pos > image.height - 30:
                    break
                # Highlight total amount
                if i == len(summary_data) - 1:
                    overlay_draw.rectangle([(x_pos, y_pos - 3), (image.width - x_pos, y_pos + 20)], 
                                          fill=(255, 200, 0, 180), outline=(255, 100, 0, 255), width=2)
                    overlay_draw.text((x_pos + 10, y_pos), data, fill=(0, 0, 0, 255))
                else:
                    overlay_draw.rectangle([(x_pos, y_pos - 3), (image.width - x_pos, y_pos + 18)], 
                                          fill=(255, 220, 180, 100))
                    overlay_draw.text((x_pos + 10, y_pos), data, fill=(0, 0, 0, 255))
                y_pos += line_height
        
        # Composite overlay
        image = Image.alpha_composite(image, overlay).convert('RGB')
        
        return image, "Digital Bill with Recognized Data"

    def _process_table_image(
        self,
        image: Image.Image,
        document_data: Dict[str, Any],
        include_annotations: bool = True
    ) -> Tuple[Image.Image, str]:
        """
        Process table - creates output image with table data displayed
        """
        overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        headers = document_data.get('headers', [])
        rows = document_data.get('rows', [])
        analysis = document_data.get('table_analysis', {})
        
        y_pos = 20
        x_pos = 20
        line_height = 22
        cell_width = (image.width - 40) // max(len(headers), 1) if headers else 100
        
        # Title Section
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 30)], 
                              fill=(0, 100, 0, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "📊 RECOGNIZED TABLE DATA", 
                         fill=(255, 255, 255, 255))
        y_pos += 40
        
        # Table Info
        info_text = f"Detected: {len(headers)} columns × {len(rows)} rows"
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 20)], 
                              fill=(200, 240, 200, 120))
        overlay_draw.text((x_pos + 10, y_pos + 2), info_text, fill=(0, 100, 0, 255))
        y_pos += 30
        
        # Draw Headers
        if headers and y_pos < image.height - 100:
            for idx, header in enumerate(headers):
                x = x_pos + (idx * cell_width)
                overlay_draw.rectangle([(x, y_pos), (x + cell_width - 5, y_pos + 20)], 
                                      fill=(100, 200, 100, 180), outline=(0, 100, 0, 255), width=1)
                overlay_draw.text((x + 5, y_pos + 3), str(header)[:15], fill=(255, 255, 255, 255))
            y_pos += 25
        
        # Draw Data Rows
        row_count = 0
        for row in rows:
            if y_pos > image.height - 30 or row_count > 15:  # Limit rows displayed
                break
            
            for idx, cell in enumerate(row if isinstance(row, list) else row.values()):
                x = x_pos + (idx * cell_width)
                overlay_draw.rectangle([(x, y_pos), (x + cell_width - 5, y_pos + 18)], 
                                      fill=(220, 240, 220, 120), outline=(0, 150, 0, 150), width=1)
                overlay_draw.text((x + 5, y_pos + 2), str(cell)[:15], fill=(0, 0, 0, 255))
            
            y_pos += 20
            row_count += 1
        
        if row_count < len(rows):
            overlay_draw.text((x_pos + 10, y_pos + 5), 
                             f"... and {len(rows) - row_count} more rows", 
                             fill=(100, 100, 100, 200))
        
        # Composite overlay
        image = Image.alpha_composite(image, overlay).convert('RGB')
        
        return image, "Digital Table with Recognized Data"

    def _process_paragraph_image(
        self,
        image: Image.Image,
        document_data: Dict[str, Any],
        include_annotations: bool = True
    ) -> Tuple[Image.Image, str]:
        """
        Process paragraph - creates output image with extracted text
        """
        overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        raw_text = document_data.get('raw_text', '')
        paragraphs = document_data.get('paragraphs', [])
        metadata = document_data.get('metadata', {})
        
        y_pos = 20
        x_pos = 20
        line_height = 20
        text_width = image.width - 40
        
        # Title
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 30)], 
                              fill=(0, 100, 200, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "📝 RECOGNIZED TEXT DATA", 
                         fill=(255, 255, 255, 255))
        y_pos += 40
        
        # Metadata
        metadata_text = f"Paragraphs: {metadata.get('total_paragraphs', 0)} | Words: {metadata.get('total_word_count', 0)} | Language: {metadata.get('detected_language', 'N/A')} | Quality: {metadata.get('text_quality', 'N/A')}"
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 20)], 
                              fill=(200, 220, 255, 120))
        overlay_draw.text((x_pos + 10, y_pos + 2), metadata_text, fill=(0, 0, 0, 255))
        y_pos += 30
        
        # Display extracted text
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 25)], 
                              fill=(100, 150, 220, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "EXTRACTED TEXT", fill=(255, 255, 255, 255))
        y_pos += 35
        
        # Wrap and display text
        if raw_text:
            words = raw_text.split()
            current_line = ""
            
            for word in words:
                test_line = current_line + " " + word if current_line else word
                
                if y_pos > image.height - 30:
                    overlay_draw.text((x_pos + 10, y_pos), "... (text continues)", 
                                     fill=(100, 100, 100, 200))
                    break
                
                if len(test_line) > 80:  # Approximate char limit
                    overlay_draw.rectangle([(x_pos, y_pos - 2), (image.width - x_pos, y_pos + 16)], 
                                          fill=(220, 240, 255, 100))
                    overlay_draw.text((x_pos + 10, y_pos), current_line, fill=(0, 0, 0, 255))
                    y_pos += line_height
                    current_line = word
                else:
                    current_line = test_line
            
            if current_line and y_pos < image.height - 30:
                overlay_draw.rectangle([(x_pos, y_pos - 2), (image.width - x_pos, y_pos + 16)], 
                                      fill=(220, 240, 255, 100))
                overlay_draw.text((x_pos + 10, y_pos), current_line, fill=(0, 0, 0, 255))
        
        # Composite overlay
        image = Image.alpha_composite(image, overlay).convert('RGB')
        
        return image, "Digital Paragraph with Recognized Text"

    def _process_notes_image(
        self,
        image: Image.Image,
        document_data: Dict[str, Any],
        include_annotations: bool = True
    ) -> Tuple[Image.Image, str]:
        """
        Process notes - creates output image with extracted content
        """
        overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        content_analysis = document_data.get('content_analysis', {})
        text_blocks = document_data.get('text_blocks', [])
        readability = document_data.get('readability', {})
        
        y_pos = 20
        x_pos = 20
        line_height = 20
        
        # Title
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 30)], 
                              fill=(100, 50, 150, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "📌 RECOGNIZED NOTES DATA", 
                         fill=(255, 255, 255, 255))
        y_pos += 40
        
        # Readability Info
        readability_text = f"Clarity: {readability.get('handwriting_clarity', 'N/A')} | Legibility: {readability.get('legible_percentage', 0)}%"
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 20)], 
                              fill=(200, 180, 255, 120))
        overlay_draw.text((x_pos + 10, y_pos + 2), readability_text, fill=(0, 0, 0, 255))
        y_pos += 30
        
        # Topics
        if content_analysis.get('topics'):
            overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 20)], 
                                  fill=(150, 100, 200, 150))
            overlay_draw.text((x_pos + 10, y_pos + 2), "TOPICS", fill=(255, 255, 255, 255))
            y_pos += 25
            
            topics_text = ", ".join(content_analysis['topics'][:5])
            overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 18)], 
                                  fill=(220, 200, 240, 100))
            overlay_draw.text((x_pos + 10, y_pos + 2), topics_text, fill=(0, 0, 0, 255))
            y_pos += 25
        
        # Key Points
        if content_analysis.get('key_points'):
            overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 20)], 
                                  fill=(150, 100, 200, 150))
            overlay_draw.text((x_pos + 10, y_pos + 2), "KEY POINTS", fill=(255, 255, 255, 255))
            y_pos += 25
            
            for point in content_analysis['key_points'][:5]:
                if y_pos > image.height - 30:
                    break
                overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 18)], 
                                      fill=(220, 200, 240, 100))
                overlay_draw.text((x_pos + 10, y_pos + 2), f"• {str(point)[:60]}", fill=(0, 0, 0, 255))
                y_pos += 20
        
        # Composite overlay
        image = Image.alpha_composite(image, overlay).convert('RGB')
        
        return image, "Digital Notes with Recognized Content"

    def _process_old_document_image(
        self,
        image: Image.Image,
        document_data: Dict[str, Any],
        include_annotations: bool = True
    ) -> Tuple[Image.Image, str]:
        """
        Process old document - creates output image with extracted information
        """
        overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        doc_info = document_data.get('document_info', {})
        characteristics = document_data.get('document_characteristics', {})
        content = document_data.get('content', {})
        
        y_pos = 20
        x_pos = 20
        line_height = 20
        
        # Title
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 30)], 
                              fill=(139, 69, 19, 150))
        overlay_draw.text((x_pos + 10, y_pos + 5), "📄 RECOGNIZED OLD DOCUMENT DATA", 
                         fill=(255, 255, 255, 255))
        y_pos += 40
        
        # Document Info Section
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 20)], 
                              fill=(180, 100, 50, 150))
        overlay_draw.text((x_pos + 10, y_pos + 2), "DOCUMENT INFO", fill=(255, 255, 255, 255))
        y_pos += 25
        
        doc_data = [
            f"Type: {doc_info.get('document_type', 'N/A')}",
            f"Date: {doc_info.get('estimated_date', 'N/A')}",
            f"Source: {doc_info.get('author_or_source', 'N/A')}",
            f"Subject: {doc_info.get('subject', 'N/A')}"
        ]
        
        for data in doc_data:
            if y_pos > image.height - 80:
                break
            overlay_draw.rectangle([(x_pos, y_pos - 2), (image.width - x_pos, y_pos + 16)], 
                                  fill=(220, 180, 140, 100))
            overlay_draw.text((x_pos + 10, y_pos), data, fill=(0, 0, 0, 255))
            y_pos += line_height
        
        y_pos += 10
        
        # Characteristics Section
        overlay_draw.rectangle([(x_pos, y_pos), (image.width - x_pos, y_pos + 20)], 
                              fill=(180, 100, 50, 150))
        overlay_draw.text((x_pos + 10, y_pos + 2), "DOCUMENT CONDITION", fill=(255, 255, 255, 255))
        y_pos += 25
        
        char_data = [
            f"Condition: {characteristics.get('document_condition', 'N/A')}",
            f"Age: {characteristics.get('estimated_age', 'N/A')}",
            f"Readability: {characteristics.get('readability_percentage', 0)}%"
        ]
        
        for data in char_data:
            if y_pos > image.height - 30:
                break
            overlay_draw.rectangle([(x_pos, y_pos - 2), (image.width - x_pos, y_pos + 16)], 
                                  fill=(220, 180, 140, 100))
            overlay_draw.text((x_pos + 10, y_pos), data, fill=(0, 0, 0, 255))
            y_pos += line_height
        
        # Composite overlay
        image = Image.alpha_composite(image, overlay).convert('RGB')
        
        return image, "Digital Old Document with Recognized Data"

    def save_image(
        self,
        image: Image.Image,
        output_path: str,
        format: str = 'PNG'
    ) -> bool:
        """
        Save image in specified format
        
        Args:
            image (Image.Image): Image to save
            output_path (str): Path where image will be saved
            format (str): Format to save in (PNG, JPG, BMP, GIF, etc.)
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            format = format.upper()
            
            if format == 'JPG':
                format = 'JPEG'
            
            # Convert to RGB if necessary for JPG
            if format == 'JPEG' and image.mode != 'RGB':
                image = image.convert('RGB')
            
            image.save(output_path, format=format)
            return True
            
        except Exception as e:
            raise Exception(f"Error saving image: {str(e)}")

    def get_image_bytes(
        self,
        image: Image.Image,
        format: str = 'PNG'
    ) -> bytes:
        """
        Get OUTPUT image as bytes in specified format
        
        Args:
            image (Image.Image): Image to convert
            format (str): Format to convert to
            
        Returns:
            bytes: Image data as bytes
        """
        try:
            format = format.upper()
            
            if format == 'JPG':
                format = 'JPEG'
            
            # Convert to RGB if necessary for JPG
            if format == 'JPEG' and image.mode != 'RGB':
                image = image.convert('RGB')
            
            img_io = BytesIO()
            image.save(img_io, format=format)
            img_io.seek(0)
            
            return img_io.getvalue()
            
        except Exception as e:
            raise Exception(f"Error converting image to bytes: {str(e)}")

    def generate_table_csv(
        self,
        document_data: Dict[str, Any]
    ) -> str:
        """
        Generate CSV from table data
        
        Args:
            document_data (Dict[str, Any]): Table data with headers and rows
            
        Returns:
            str: CSV formatted data
        """
        try:
            headers = document_data.get('headers', [])
            rows = document_data.get('rows', [])
            
            csv_lines = []
            
            # Add headers
            if headers:
                csv_lines.append(','.join([f'"{h}"' if ',' in str(h) else str(h) for h in headers]))
            
            # Add rows
            for row in rows:
                if isinstance(row, list):
                    csv_lines.append(','.join([f'"{c}"' if ',' in str(c) else str(c) for c in row]))
                elif isinstance(row, dict):
                    csv_lines.append(','.join([f'"{v}"' if ',' in str(v) else str(v) for v in row.values()]))
            
            return '\n'.join(csv_lines)
            
        except Exception as e:
            raise Exception(f"Error generating CSV: {str(e)}")
