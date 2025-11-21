

import streamlit as st
import os
from pathlib import Path
from dotenv import load_dotenv
import tempfile
from datetime import datetime

# Import custom modules
from utils.gemini_service import GeminiService
from utils.excel_generator import ExcelGenerator
from utils.document_analyzer import DocumentAnalyzer, DocumentType
from utils.text_processor import TextProcessor
from utils.image_processor import ImageProcessor

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Multi-Document Digitization",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        color: #1f77b4;
        font-size: 2.5em;
        font-weight: bold;
        margin-bottom: 0.5em;
    }
    .sub-header {
        color: #555;
        font-size: 1.2em;
        margin-bottom: 1em;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1em;
        border-radius: 5px;
        margin: 1em 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 1em;
        border-radius: 5px;
        margin: 1em 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
        padding: 1em;
        border-radius: 5px;
        margin: 1em 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        color: #856404;
        padding: 1em;
        border-radius: 5px;
        margin: 1em 0;
    }
    </style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if 'parsed_documents' not in st.session_state:
        st.session_state.parsed_documents = []
    if 'api_key' not in st.session_state:
        # Load API key from environment (GEMINI_API_KEY from .env)
        api_key = os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY', '')
        st.session_state.api_key = api_key
    if 'gemini_service' not in st.session_state:
        st.session_state.gemini_service = None
    if 'document_analyzer' not in st.session_state:
        st.session_state.document_analyzer = None
    if 'last_analysis' not in st.session_state:
        st.session_state.last_analysis = None


def get_gemini_service():
    """Get or initialize Gemini service"""
    if not st.session_state.api_key:
        st.error("Google Gemini API key not found. Please set GEMINI_API_KEY in .env file.")
        return None
    
    if st.session_state.gemini_service is None:
        try:
            st.session_state.gemini_service = GeminiService(st.session_state.api_key)
        except Exception as e:
            st.error(f"Failed to initialize Gemini Service: {str(e)}")
            return None
    
    return st.session_state.gemini_service


def get_document_analyzer():
    """Get or initialize Document Analyzer"""
    if not st.session_state.api_key:
        return None
    
    if st.session_state.document_analyzer is None:
        try:
            st.session_state.document_analyzer = DocumentAnalyzer(st.session_state.api_key)
        except Exception as e:
            st.error(f"Failed to initialize Document Analyzer: {str(e)}")
            return None
    
    return st.session_state.document_analyzer


def process_document_image(uploaded_file, document_type="auto", auto_detect=True):
    """Process uploaded document image with automatic type detection"""
    try:
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp_file:
            tmp_file.write(uploaded_file.getbuffer())
            tmp_path = tmp_file.name
        
        # Auto-detect document type if enabled
        if auto_detect and document_type == "auto":
            analyzer = get_document_analyzer()
            if analyzer:
                with st.spinner("🔍 Analyzing document type..."):
                    analysis = analyzer.detect_document_type(tmp_path)
                    detected_type = analysis.get('document_type', 'unknown')
                    st.session_state.last_analysis = analysis
            else:
                detected_type = "bill_invoice"
        else:
            detected_type = document_type
        
        # Initialize Gemini service
        gemini_service = get_gemini_service()
        if not gemini_service:
            return None
        
        # Parse document based on type
        with st.spinner(f"🔄 Parsing {detected_type.replace('_', ' ')} with OCR Model..."):
            document_data = gemini_service.parse_document(tmp_path, detected_type)
        
        # Add metadata - keep original image path for digital image generation
        document_data['processed_at'] = datetime.now().isoformat()
        document_data['source_type'] = detected_type
        document_data['original_image_path'] = tmp_path
        
        # Store parsed document
        st.session_state.parsed_documents.append(document_data)
        
        return document_data
        
    except Exception as e:
        st.error(f"Error processing document: {str(e)}")
        return None


def generate_excel_download(document_data):
    """Generate Excel file from document data - ONLY for tables"""
    try:
        doc_type = document_data.get('source_type', 'document')
        
        # Only generate Excel for handwritten_table documents
        if doc_type != 'handwritten_table':
            return None, None
        
        excel_gen = ExcelGenerator()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"table_{timestamp}.xlsx"
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
            tmp_path = tmp.name
        
        # Generate Excel
        if excel_gen.create_table_excel(document_data, tmp_path):
            with open(tmp_path, 'rb') as f:
                excel_data = f.read()
            
            os.unlink(tmp_path)
            
            return excel_data, filename
        else:
            st.error("Failed to generate Excel file")
            return None, None
            
    except Exception as e:
        st.error(f"Error generating Excel: {str(e)}")
        return None, None


def generate_reconstructed_text_image(document_data, image_format='PNG'):
    """Generate reconstructed text image on white background"""
    try:
        processor = ImageProcessor()
        
        # Generate reconstructed text image
        reconstructed_image = processor.generate_reconstructed_text_image(document_data)
        
        # Get image bytes
        image_bytes = processor.get_image_bytes(reconstructed_image, image_format)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reconstructed_text_{timestamp}.{image_format.lower()}"
        
        return image_bytes, filename
        
    except Exception as e:
        st.error(f"Error generating reconstructed text image: {str(e)}")
        return None, None


def generate_reconstructed_table_image(document_data, image_format='PNG'):
    """Generate reconstructed table image on white background"""
    try:
        processor = ImageProcessor()
        
        # Generate reconstructed table image
        reconstructed_image = processor.generate_reconstructed_table_image(document_data)
        
        # Get image bytes
        image_bytes = processor.get_image_bytes(reconstructed_image, image_format)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reconstructed_table_{timestamp}.{image_format.lower()}"
        
        return image_bytes, filename
        
    except Exception as e:
        st.error(f"Error generating reconstructed table image: {str(e)}")
        return None, None


def generate_digital_image(document_data, original_image_path, doc_type, image_format='PNG'):
    """Generate digital image from recognized document data"""
    try:
        processor = ImageProcessor()
        
        # Generate digital image with overlaid recognized data
        digital_image, description = processor.generate_digital_image(
            original_image_path,
            document_data,
            doc_type,
            include_annotations=True
        )
        
        # Get image bytes in requested format
        image_bytes = processor.get_image_bytes(digital_image, image_format)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"digital_{doc_type}_{timestamp}.{image_format.lower()}"
        
        return image_bytes, filename, description
        
    except Exception as e:
        st.error(f"Error generating digital image: {str(e)}")
        return None, None, None


def generate_csv_from_table(document_data):
    """Generate CSV from table data"""
    try:
        processor = ImageProcessor()
        csv_data = processor.generate_table_csv(document_data)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"table_{timestamp}.csv"
        
        return csv_data.encode(), filename
        
    except Exception as e:
        st.error(f"Error generating CSV: {str(e)}")
        return None, None


def get_supported_formats(doc_type):
    """Get supported export formats for document type"""
    processor = ImageProcessor()
    return processor.get_supported_formats(doc_type)


def display_bill_data(bill_data):
    """Display parsed bill data in organized tabs"""
    tabs = st.tabs([
        "📋 Bill Details",
        "🏢 Vendor Info",
        "👤 Customer Info",
        "📦 Line Items",
        "💰 Summary",
        "💳 Payment Info"
    ])
    
    # Bill Details Tab
    with tabs[0]:
        bill_details = bill_data.get('bill_details', {})
        st.write(f"**Bill Number:** {bill_details.get('bill_number', 'N/A')}")
        st.write(f"**Bill Date:** {bill_details.get('bill_date', 'N/A')}")
        st.write(f"**Due Date:** {bill_details.get('due_date', 'N/A')}")
        st.write(f"**Billing Period:** {bill_details.get('bill_period', 'N/A')}")
    
    # Vendor Info Tab
    with tabs[1]:
        vendor_info = bill_data.get('vendor_info', {})
        st.write(f"**Name:** {vendor_info.get('name', 'N/A')}")
        st.write(f"**Address:** {vendor_info.get('address', 'N/A')}")
        st.write(f"**Phone:** {vendor_info.get('phone', 'N/A')}")
        st.write(f"**Email:** {vendor_info.get('email', 'N/A')}")
        st.write(f"**Tax ID:** {vendor_info.get('tax_id', 'N/A')}")
    
    # Customer Info Tab
    with tabs[2]:
        customer_info = bill_data.get('customer_info', {})
        st.write(f"**Name:** {customer_info.get('name', 'N/A')}")
        st.write(f"**Address:** {customer_info.get('address', 'N/A')}")
        st.write(f"**Phone:** {customer_info.get('phone', 'N/A')}")
        st.write(f"**Email:** {customer_info.get('email', 'N/A')}")
    
    # Line Items Tab
    with tabs[3]:
        line_items = bill_data.get('line_items', [])
        if line_items:
            items_data = []
            for item in line_items:
                items_data.append({
                    'Item #': item.get('item_number', ''),
                    'Description': item.get('description', ''),
                    'Quantity': item.get('quantity', ''),
                    'Unit Price': item.get('unit_price', ''),
                    'Total': item.get('total', '')
                })
            st.dataframe(items_data, use_container_width=True)
        else:
            st.info("No line items found")
    
    # Summary Tab
    with tabs[4]:
        summary = bill_data.get('summary', {})
        st.write(f"**Subtotal:** {summary.get('subtotal', 'N/A')}")
        st.write(f"**Tax Rate:** {summary.get('tax_rate', 'N/A')}")
        st.write(f"**Tax Amount:** {summary.get('tax', 'N/A')}")
        st.write(f"**Discount:** {summary.get('discount', 'N/A')}")
        st.write(f"**Total Amount:** {summary.get('total_amount', 'N/A')}")
        st.write(f"**Currency:** {summary.get('currency', 'N/A')}")
    
    # Payment Info Tab
    with tabs[5]:
        payment_info = bill_data.get('payment_info', {})
        st.write(f"**Payment Method:** {payment_info.get('payment_method', 'N/A')}")
        st.write(f"**Bank Details:** {payment_info.get('bank_details', 'N/A')}")
        st.write(f"**Reference Number:** {payment_info.get('reference_number', 'N/A')}")
        if bill_data.get('notes'):
            st.write(f"**Notes:** {bill_data.get('notes')}")


def display_paragraph_data(paragraph_data):
    """Display extracted paragraph data"""
    tabs = st.tabs([
        "📝 Full Text",
        "📚 Paragraphs",
        "🔍 Elements",
        "📊 Metadata"
    ])
    
    with tabs[0]:
        st.text_area("Full Extracted Text", value=paragraph_data.get('raw_text', ''), height=300, disabled=True)
    
    with tabs[1]:
        paragraphs = paragraph_data.get('paragraphs', [])
        if paragraphs:
            for para in paragraphs:
                with st.expander(f"Paragraph {para.get('paragraph_number', '?')} ({para.get('word_count', 0)} words)"):
                    st.write(para.get('text', ''))
        else:
            st.info("No paragraphs found")
    
    with tabs[2]:
        elements = paragraph_data.get('extracted_elements', {})
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if elements.get('dates'):
                st.subheader("📅 Dates")
                for date in elements['dates']:
                    st.write(f"• {date}")
        
        with col2:
            if elements.get('numbers'):
                st.subheader("🔢 Numbers")
                for num in elements['numbers']:
                    st.write(f"• {num}")
        
        with col3:
            if elements.get('proper_nouns'):
                st.subheader("🏷️ Names & Places")
                for noun in elements['proper_nouns']:
                    st.write(f"• {noun}")
    
    with tabs[3]:
        metadata = paragraph_data.get('metadata', {})
        st.write(f"**Total Paragraphs:** {metadata.get('total_paragraphs', 'N/A')}")
        st.write(f"**Total Words:** {metadata.get('total_word_count', 'N/A')}")
        st.write(f"**Language:** {metadata.get('detected_language', 'N/A')}")
        st.write(f"**Quality:** {metadata.get('text_quality', 'N/A')}")
        st.write(f"**Has Numbers:** {'Yes' if metadata.get('has_numbers') else 'No'}")
        st.write(f"**Has Dates:** {'Yes' if metadata.get('has_dates') else 'No'}")


def display_table_data(table_data):
    """Display extracted table data"""
    tabs = st.tabs([
        "📋 Table",
        "📊 Analysis",
        "🎯 Quality"
    ])
    
    with tabs[0]:
        headers = table_data.get('headers', [])
        rows = table_data.get('rows', [])
        
        if headers and rows:
            # Create table display
            table_data_list = []
            for row in rows:
                row_dict = {}
                for i, header in enumerate(headers):
                    row_dict[header] = row[i] if i < len(row) else ''
                table_data_list.append(row_dict)
            
            st.dataframe(table_data_list, use_container_width=True)
        else:
            st.info("No table data available")
    
    with tabs[1]:
        analysis = table_data.get('table_analysis', {})
        st.metric("Columns", analysis.get('detected_column_count', 0))
        st.metric("Rows", analysis.get('detected_row_count', 0))
        st.write(f"**Quality:** {analysis.get('table_quality', 'N/A')}")
        st.write(f"**Has Headers:** {'Yes' if analysis.get('has_headers') else 'No'}")
        st.write(f"**Structure Clarity:** {analysis.get('structure_clarity', 'N/A')}")
    
    with tabs[2]:
        quality = table_data.get('data_quality', {})
        st.write(f"**Completeness:** {quality.get('completeness', 'N/A')}")
        st.write(f"**Consistency:** {quality.get('consistency', 'N/A')}")
        
        if quality.get('issues'):
            st.warning("**Data Quality Issues:**")
            for issue in quality['issues']:
                st.write(f"- {issue}")


def display_notes_data(notes_data):
    """Display extracted notes data"""
    tabs = st.tabs([
        "📝 Content",
        "🎯 Analysis",
        "📖 Structure"
    ])
    
    with tabs[0]:
        text_blocks = notes_data.get('text_blocks', [])
        if text_blocks:
            for block in text_blocks:
                with st.expander(f"[{block.get('type', 'note').upper()}] Block {block.get('block_number', '?')}"):
                    st.write(block.get('content', ''))
        else:
            st.text_area("Extracted Text", value=notes_data.get('extracted_text', ''), height=300, disabled=True)
    
    with tabs[1]:
        content = notes_data.get('content_analysis', {})
        
        if content.get('topics'):
            st.subheader("📌 Topics")
            for topic in content['topics']:
                st.write(f"• {topic}")
        
        if content.get('key_points'):
            st.subheader("⭐ Key Points")
            for point in content['key_points']:
                st.write(f"• {point}")
    
    with tabs[2]:
        structure = notes_data.get('structure', {})
        readability = notes_data.get('readability', {})
        
        st.write(f"**Has Bullet Points:** {'Yes' if structure.get('has_bullet_points') else 'No'}")
        st.write(f"**Has Numbering:** {'Yes' if structure.get('has_numbering') else 'No'}")
        st.write(f"**Clarity:** {readability.get('handwriting_clarity', 'N/A')}")
        st.write(f"**Legibility:** {readability.get('legible_percentage', 0)}%")


def display_old_document_data(doc_data):
    """Display old document extraction data"""
    tabs = st.tabs([
        "📄 Content",
        "📋 Info",
        "⚠️ Condition"
    ])
    
    with tabs[0]:
        st.text_area("Extracted Content", value=doc_data.get('content', {}).get('extracted_text', ''), height=300, disabled=True)
        
        sections = doc_data.get('content', {}).get('structured_sections', [])
        if sections:
            st.subheader("Document Sections")
            for section in sections:
                with st.expander(f"{section.get('section_name', 'Section')} (Confidence: {section.get('confidence', 0):.0%})"):
                    st.write(section.get('content', ''))
    
    with tabs[1]:
        doc_info = doc_data.get('document_info', {})
        st.write(f"**Type:** {doc_info.get('document_type', 'N/A')}")
        st.write(f"**Date:** {doc_info.get('estimated_date', 'N/A')}")
        st.write(f"**Source:** {doc_info.get('author_or_source', 'N/A')}")
        st.write(f"**Subject:** {doc_info.get('subject', 'N/A')}")
    
    with tabs[2]:
        characteristics = doc_data.get('document_characteristics', {})
        st.write(f"**Condition:** {characteristics.get('document_condition', 'N/A')}")
        st.write(f"**Age:** {characteristics.get('estimated_age', 'N/A')}")
        st.write(f"**Readability:** {characteristics.get('readability_percentage', 0)}%")
        
        if characteristics.get('quality_issues'):
            st.warning("**Quality Issues:**")
            for issue in characteristics['quality_issues']:
                st.write(f"- {issue}")


def display_document_data(document_data):
    """Display parsed document data based on type"""
    doc_type = document_data.get('source_type', 'bill_invoice')
    
    if doc_type == "bill_invoice":
        display_bill_data(document_data)
    elif doc_type == "handwritten_paragraph":
        display_paragraph_data(document_data)
    elif doc_type == "handwritten_table":
        display_table_data(document_data)
    elif doc_type == "handwritten_notes":
        display_notes_data(document_data)
    elif doc_type == "old_document":
        display_old_document_data(document_data)
    else:
        display_bill_data(document_data)


def main():
    """Main application"""
    initialize_session_state()
    
    # Header
    st.markdown('<div class="main-header">📄 Multi-Document Parser</div>', 
                unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Upload handwritten documents (bills, tables, paragraphs, notes, old documents) and extract data automatically</div>', 
                unsafe_allow_html=True)
    
    st.divider()
    
    # Processing Options
    options_col1, options_col2, options_col3 = st.columns([1, 1, 2])
    
    with options_col1:
        auto_detect = st.checkbox("Auto-detect document type", value=True, help="Automatically detect document type using AI")
    
    with options_col2:
        if not auto_detect:
            doc_type = st.selectbox(
                "Document Type",
                ["bill_invoice", "handwritten_paragraph", "handwritten_table", 
                 "handwritten_notes", "old_document"],
                help="Select the type of document"
            )
        else:
            doc_type = "auto"
    
    with options_col3:
        if st.session_state.parsed_documents:
            col_info, col_clear = st.columns([2, 1])
            with col_info:
                st.markdown(f"**✅ {len(st.session_state.parsed_documents)} document(s) processed**")
            with col_clear:
                if st.button("🗑️ Clear History", use_container_width=True):
                    st.session_state.parsed_documents = []
                    st.rerun()
    
    st.divider()
    
    # Main content area with proper column layout
    col1, col2 = st.columns([1, 1], gap="medium")
    
    # Left column - Upload area
    with col1:
        st.subheader("📤 Upload Document Image")
        uploaded_file = st.file_uploader(
            "Choose an image of any handwritten or scanned document",
            type=["jpg", "jpeg", "png", "gif", "bmp"],
            help="Supported formats: JPG, PNG, GIF, BMP"
        )
        
        if uploaded_file:
            # Display uploaded image
            st.image(uploaded_file, caption="Uploaded Document", use_column_width=True)
            
            if st.button("Initializing document", key="parse_button", use_container_width=True):
                if not st.session_state.api_key:
                    st.error("❌ Google Gemini API Key not found. Please set GEMINI_API_KEY in .env file.")
                else:
                    document_data = process_document_image(uploaded_file, doc_type, auto_detect)
    
    # Right column - Parsed data preview
    with col2:
        st.subheader("📊 Parsed Data Preview")
        
        if st.session_state.parsed_documents:
            # Select which document to view
            if len(st.session_state.parsed_documents) > 1:
                selected_doc_idx = st.selectbox(
                    "Select Document:",
                    range(len(st.session_state.parsed_documents)),
                    format_func=lambda x: f"Document {x + 1} ({st.session_state.parsed_documents[x].get('source_type', 'unknown').replace('_', ' ')})"
                )
            else:
                selected_doc_idx = 0
            
            selected_document = st.session_state.parsed_documents[selected_doc_idx]
            
            # Display document data
            display_document_data(selected_document)
        else:
            st.markdown('<div class="info-box">📌 Upload and parse a document to see the extracted data here</div>', 
                       unsafe_allow_html=True)
    
    # Show success message below columns
    if st.session_state.parsed_documents:
        st.markdown('<div class="success-box">✅ Document parsed successfully!</div>', 
                  unsafe_allow_html=True)
        
        # Show analysis if available
        if st.session_state.last_analysis:
            with st.expander("📊 Document Analysis"):
                analysis = st.session_state.last_analysis
                col_a1, col_a2 = st.columns(2)
                with col_a1:
                    st.write(f"**Type:** {analysis.get('document_type', 'Unknown').replace('_', ' ')}")
                    st.write(f"**Quality:** {analysis.get('document_characteristics', {}).get('quality', 'Unknown')}")
                with col_a2:
                    st.write(f"**Confidence:** {analysis.get('confidence', 0):.0%}")
                    st.write(f"**Handwritten:** {'Yes' if analysis.get('document_characteristics', {}).get('is_handwritten') else 'No'}")
    
    # Download options (outside columns to avoid nesting issue)
    if st.session_state.parsed_documents:
        st.divider()
        st.subheader("💾 Download Options")
        
        selected_document = st.session_state.parsed_documents[selected_doc_idx]
        doc_type = selected_document.get('source_type', 'bill_invoice')
        original_image_path = selected_document.get('original_image_path')
        
        # Get supported formats for this document type
        supported_formats = get_supported_formats(doc_type)
        
        # Format selection
        st.markdown("**Select Download Format:**")
        format_cols = st.columns(min(len(supported_formats), 4))
        selected_format = None
        
        for idx, fmt in enumerate(supported_formats):
            with format_cols[idx % len(format_cols)]:
                if st.button(fmt, key=f"fmt_{idx}", use_container_width=True):
                    selected_format = fmt
        
        if selected_format:
            st.write(f"📥 Generating download for format: **{selected_format}**")
            
            # Handle different formats
            if selected_format == 'XLSX':
                # Excel only for tables
                excel_data, filename = generate_excel_download(selected_document)
                if excel_data:
                    st.download_button(
                        label=f"⬇️ Download as {selected_format}",
                        data=excel_data,
                        file_name=filename,
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
            
            elif selected_format == 'CSV':
                # CSV only for tables
                csv_data, filename = generate_csv_from_table(selected_document)
                if csv_data:
                    st.download_button(
                        label=f"⬇️ Download as {selected_format}",
                        data=csv_data,
                        file_name=filename,
                        mime="text/csv",
                        use_container_width=True
                    )
            
            elif selected_format == 'TXT':
                # Text export
                if doc_type == 'handwritten_paragraph':
                    text_content = selected_document.get('raw_text', '')
                    if text_content:
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"text_{timestamp}.txt"
                        st.download_button(
                            label=f"⬇️ Download as {selected_format}",
                            data=text_content.encode(),
                            file_name=filename,
                            mime="text/plain",
                            use_container_width=True
                        )
                elif doc_type == 'handwritten_notes':
                    text_content = selected_document.get('extracted_text', '')
                    if text_content:
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"notes_{timestamp}.txt"
                        st.download_button(
                            label=f"⬇️ Download as {selected_format}",
                            data=text_content.encode(),
                            file_name=filename,
                            mime="text/plain",
                            use_container_width=True
                        )
            
            elif selected_format == 'JSON':
                # JSON export for notes only
                import json
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"document_{timestamp}.json"
                
                # Create a copy without the image path for cleaner JSON
                doc_for_export = {k: v for k, v in selected_document.items() if k != 'original_image_path'}
                json_data = json.dumps(doc_for_export, indent=2)
                
                st.download_button(
                    label=f"⬇️ Download as {selected_format}",
                    data=json_data.encode(),
                    file_name=filename,
                    mime="application/json",
                    use_container_width=True
                )
            
            elif selected_format in ['PNG', 'JPG', 'BMP', 'GIF']:
                # Digital image generation (not for tables)
                if doc_type != 'handwritten_table':
                    if original_image_path:
                        with st.spinner(f"✨ Generating digital {selected_format} image with recognized data..."):
                            image_bytes, filename, description = generate_digital_image(
                                selected_document,
                                original_image_path,
                                doc_type,
                                selected_format
                            )
                            
                            if image_bytes:
                                # Determine MIME type
                                mime_types = {
                                    'PNG': 'image/png',
                                    'JPG': 'image/jpeg',
                                    'BMP': 'image/bmp',
                                    'GIF': 'image/gif'
                                }
                                
                                st.success(f"✅ Digital image generated: {description}")
                                st.download_button(
                                    label=f"⬇️ Download as {selected_format}",
                                    data=image_bytes,
                                    file_name=filename,
                                    mime=mime_types.get(selected_format, 'image/png'),
                                    use_container_width=True
                                )
                    else:
                        st.error("Original image not available for digital image generation")
            
            elif selected_format == 'TEXT_IMAGE':
                # Reconstructed text image on white background (for paragraphs and notes)
                if doc_type in ['handwritten_paragraph', 'handwritten_notes']:
                    with st.spinner("✨ Generating reconstructed text image on white background..."):
                        image_bytes, filename = generate_reconstructed_text_image(selected_document, 'PNG')
                        
                        if image_bytes:
                            st.success("✅ Reconstructed text image generated with white background")
                            st.download_button(
                                label="⬇️ Download Reconstructed Image",
                                data=image_bytes,
                                file_name=filename,
                                mime="image/png",
                                use_container_width=True
                            )
                            
                            # Show preview
                            with st.expander("👁️ Preview Reconstructed Image"):
                                st.image(image_bytes, caption="Reconstructed Text Image", use_column_width=True)
                else:
                    st.error("TEXT_IMAGE format is only available for paragraph and notes documents")
            
            elif selected_format == 'TABLE_IMAGE':
                # Reconstructed table image on white background (for tables only)
                if doc_type == 'handwritten_table':
                    with st.spinner("✨ Generating reconstructed table image on white background..."):
                        image_bytes, filename = generate_reconstructed_table_image(selected_document, 'PNG')
                        
                        if image_bytes:
                            st.success("✅ Reconstructed table image generated with white background")
                            st.download_button(
                                label="⬇️ Download Reconstructed Image",
                                data=image_bytes,
                                file_name=filename,
                                mime="image/png",
                                use_container_width=True
                            )
                            
                            # Show preview
                            with st.expander("👁️ Preview Reconstructed Image"):
                                st.image(image_bytes, caption="Reconstructed Table Image", use_column_width=True)
                else:
                    st.error("TABLE_IMAGE format is only available for table documents")
            
            elif selected_format == 'PDF':
                st.info("📄 PDF export coming soon! For now, use the image or other formats.")
        
        st.divider()
        
        # Batch export option
        if len(st.session_state.parsed_documents) > 1:
            st.markdown("**Batch Export:**")
            
            # Check if any tables exist for batch table export
            has_tables = any(doc.get('source_type') == 'handwritten_table' for doc in st.session_state.parsed_documents)
            
            batch_col1, batch_col2 = st.columns(2)
            
            with batch_col1:
                if has_tables:
                    if st.button("📊 Export All Tables as XLSX", use_container_width=True):
                        try:
                            from openpyxl import Workbook
                            from openpyxl.styles import Font, PatternFill, Alignment
                            
                            wb = Workbook()
                            wb.remove(wb.active)  # Remove default sheet
                            
                            excel_gen = ExcelGenerator()
                            table_count = 0
                            
                            for idx, doc in enumerate(st.session_state.parsed_documents):
                                if doc.get('source_type') == 'handwritten_table':
                                    table_count += 1
                                    ws = wb.create_sheet(f"Table {table_count}")
                                    
                                    headers = doc.get('headers', [])
                                    rows = doc.get('rows', [])
                                    
                                    # Add headers
                                    if headers:
                                        for col, header in enumerate(headers, 1):
                                            cell = ws.cell(row=1, column=col)
                                            cell.value = header
                                            cell.font = Font(bold=True, color="FFFFFF")
                                            cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                                    
                                    # Add data rows
                                    for row_idx, row in enumerate(rows, 2):
                                        for col_idx, value in enumerate(row, 1):
                                            ws.cell(row=row_idx, column=col_idx).value = value
                            
                            if table_count > 0:
                                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                filename = f"all_tables_{timestamp}.xlsx"
                                
                                with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
                                    tmp_path = tmp.name
                                
                                wb.save(tmp_path)
                                
                                with open(tmp_path, 'rb') as f:
                                    excel_data = f.read()
                                
                                os.unlink(tmp_path)
                                
                                st.download_button(
                                    label="⬇️ Download All Tables",
                                    data=excel_data,
                                    file_name=filename,
                                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                    use_container_width=True
                                )
                                st.success(f"✅ {table_count} table(s) exported")
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
            
            with batch_col2:
                if st.button("📋 Export All as JSON", use_container_width=True):
                    try:
                        import json
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"all_documents_{timestamp}.json"
                        
                        all_docs = []
                        for doc in st.session_state.parsed_documents:
                            doc_copy = {k: v for k, v in doc.items() if k != 'original_image_path'}
                            all_docs.append(doc_copy)
                        
                        json_data = json.dumps(all_docs, indent=2)
                        
                        st.download_button(
                            label="⬇️ Download All",
                            data=json_data.encode(),
                            file_name=filename,
                            mime="application/json",
                            use_container_width=True
                        )
                        st.success("✅ All documents exported")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
    
    # Footer
    st.divider()
    st.markdown("""
    ---
    **Multi-Document Parser** | Supports: Bills • Paragraphs • Tables • Notes • Old Documents | v2.0
    """)


if __name__ == "__main__":
    main()
