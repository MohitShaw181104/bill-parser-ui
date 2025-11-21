# 📄 Multi-Document Parser - Comprehensive AI-Powered Document Processing

**Version 2.0** - Enhanced to handle all types of handwritten and scanned documents with intelligent extraction and formatting.

## 🎯 Overview

The Multi-Document Parser is a sophisticated AI-powered application that uses Google Gemini 2.0 Flash API to:

- **Automatically detect** document types (bills, paragraphs, tables, notes, old documents)
- **Extract text** with high accuracy using advanced OCR
- **Structure data** automatically into usable formats
- **Convert** handwritten documents into digital formats
- **Export** results as professionally formatted Excel files

### Supported Document Types

| Document Type | Use Cases | Output |
|---|---|---|
| **Bill/Invoice** | Receipts, invoices, billing statements, expense documents | Structured Excel with vendor, customer, line items, and payment info |
| **Handwritten Paragraph** | Essays, letters, narrative text, stories | Formatted text with metadata and extracted elements |
| **Handwritten Table** | Columns, rows, structured tabular data, records | Excel spreadsheet with detected headers and data |
| **Handwritten Notes** | Quick notes, sketches, annotations, brainstorming | Organized content with topics, key points, and structure |
| **Old Document** | Aged/faded documents, historical records, archives | Digitized content with quality assessment and recovery recommendations |

## 🚀 Features

### Smart Document Analysis
- **Automatic Type Detection**: AI-powered classification of document types
- **Quality Assessment**: Evaluates document quality and readability
- **Structure Recognition**: Detects columns, rows, paragraphs, and organization
- **Language Detection**: Supports multiple languages
- **OCR Optimization**: Specialized processing for handwritten and degraded text

### Advanced Text Extraction
- **Paragraph Extraction**: Properly segmented and formatted paragraphs
- **Table Recognition**: Accurate column and row detection with headers
- **Entity Extraction**: Automatically identifies dates, numbers, names, and places
- **Text Cleaning**: Removes artifacts and corrects common OCR errors
- **Confidence Metrics**: Provides reliability scores for extracted data

### Flexible Export
- **Excel Generation**: Professional Excel files with formatting
- **Multiple Tabs**: Organized data in separate sheets by type
- **Styled Output**: Color-coded headers, borders, proper alignment
- **Batch Processing**: Export multiple documents at once
- **Format Options**: Different templates for each document type

## 📋 Installation

### Prerequisites
- Python 3.8+
- Google Gemini API Key

### Setup Steps

1. **Clone and Navigate**
```bash
cd bill-parser-ui
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure Environment**
Create `.env` file:
```
GOOGLE_API_KEY=your_gemini_api_key_here
```

4. **Run Application**
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

## 🔑 Getting Your Gemini API Key

1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Click "Create API Key"
3. Copy the generated key
4. Add to `.env` file or paste directly in the app sidebar

## 📖 Usage Guide

### Basic Workflow

1. **Upload Document**
   - Click "📤 Upload Document Image"
   - Select JPG, PNG, GIF, or BMP file
   - Image will be displayed for preview

2. **Configure Processing**
   - Enable/disable "Auto-detect document type"
   - Manually select type if needed
   - Choose processing options

3. **Parse Document**
   - Click "🔍 Parse Document with Gemini"
   - Wait for AI analysis and extraction
   - View success message upon completion

4. **Review Results**
   - Browse extracted data in organized tabs
   - View analysis and quality metrics
   - Check detected elements and metadata

5. **Export Data**
   - Click "📥 Download as Excel"
   - Receive professionally formatted file
   - Open in Excel/Sheets for further processing

### Advanced Features

#### Document Type Specific Processing

**Bill/Invoice Processing**
- Extracts vendor and customer information
- Identifies line items with quantities and prices
- Calculates totals, taxes, and discounts
- Extracts payment and banking details
- Generates invoice-style Excel output

**Paragraph Processing**
- Segments into individual paragraphs
- Counts words and estimates reading time
- Detects and extracts dates, numbers, names
- Assesses text quality and language
- Outputs formatted text document

**Table Processing**
- Detects column count and row structure
- Identifies headers automatically
- Assesses data completeness and consistency
- Detects column data types (text/number/currency/date)
- Exports as spreadsheet with proper formatting

**Notes Processing**
- Identifies organization structure (bullets, numbering)
- Extracts key points and topics
- Assesses handwriting clarity
- Handles sketches and annotations
- Outputs structured notes document

**Old Document Processing**
- Handles degraded and faded text
- Estimates document age and condition
- Provides quality recovery recommendations
- Segments into readable sections
- Preserves historical formatting

### Batch Processing

Process multiple documents at once:
1. Upload and parse first document
2. Upload and parse additional documents
3. Select each document from "Select Document" dropdown
4. Click "📥 Download All Documents as Excel" for summary

## 🏗️ Architecture

### Module Structure

```
utils/
├── __init__.py
├── gemini_service.py         # API interactions and document parsing
├── document_analyzer.py      # Document type detection and analysis
├── text_processor.py         # Text extraction and cleaning utilities
└── excel_generator.py        # Excel file generation for all types
```

### Key Classes

#### GeminiService
Handles all API interactions with Gemini 2.0 Flash:
- `parse_bill_image()` - Bill/invoice extraction
- `parse_handwritten_paragraph()` - Paragraph text extraction
- `parse_handwritten_table()` - Table data extraction
- `parse_handwritten_notes()` - Notes and sketches extraction
- `parse_old_document()` - Legacy document processing
- `parse_document()` - Auto-routing based on type

#### DocumentAnalyzer
Analyzes and classifies documents:
- `detect_document_type()` - Identifies document category
- `is_table_document()` - Checks for tabular content
- `is_paragraph_document()` - Checks for narrative content
- `suggest_extraction_method()` - Recommends processing approach
- `get_quality_assessment()` - Evaluates document quality

#### TextProcessor
Processes and structures extracted text:
- `clean_handwritten_text()` - Removes artifacts
- `extract_table_structure()` - Parses tabular data
- `extract_paragraphs()` - Segments narrative text
- `extract_dates()` - Identifies date patterns
- `extract_currency_amounts()` - Finds financial data
- `normalize_table_data()` - Standardizes table format

#### ExcelGenerator
Creates formatted Excel files:
- `create_document_excel()` - Routes to appropriate formatter
- `create_bill_excel()` - Bill/invoice formatting
- `create_paragraph_excel()` - Text document formatting
- `create_table_excel()` - Spreadsheet formatting
- `create_notes_excel()` - Notes formatting
- `create_old_document_excel()` - Legacy document formatting
- `create_summary_excel()` - Multi-document summaries

## 📊 Data Structures

### Bill/Invoice Output
```json
{
  "document_type": "bill_invoice",
  "vendor_info": { "name", "address", "phone", "email", "tax_id" },
  "customer_info": { "name", "address", "phone", "email" },
  "bill_details": { "bill_number", "bill_date", "due_date" },
  "line_items": [ { "item_number", "description", "quantity", "unit_price", "total" } ],
  "summary": { "subtotal", "tax", "tax_rate", "discount", "total_amount", "currency" },
  "payment_info": { "payment_method", "bank_details", "reference_number" }
}
```

### Paragraph Output
```json
{
  "document_type": "handwritten_paragraph",
  "raw_text": "full extracted text",
  "paragraphs": [ { "paragraph_number", "text", "word_count" } ],
  "metadata": { "total_paragraphs", "total_word_count", "detected_language", "text_quality" },
  "extracted_elements": { "dates", "numbers", "proper_nouns" }
}
```

### Table Output
```json
{
  "document_type": "handwritten_table",
  "headers": ["column1", "column2", ...],
  "rows": [ [cell1, cell2, ...], ... ],
  "table_analysis": { "has_headers", "detected_row_count", "detected_column_count" },
  "data_quality": { "completeness", "consistency", "issues" }
}
```

### Notes Output
```json
{
  "document_type": "handwritten_notes",
  "extracted_text": "full text content",
  "text_blocks": [ { "block_number", "type", "content" } ],
  "structure": { "has_bullet_points", "has_numbering", "organization_level" },
  "content_analysis": { "topics", "key_points" },
  "readability": { "handwriting_clarity", "text_density", "legible_percentage" }
}
```

### Old Document Output
```json
{
  "document_type": "old_document",
  "document_info": { "document_type", "estimated_date", "author_or_source", "subject" },
  "content": { 
    "extracted_text": "...",
    "structured_sections": [ { "section_name", "content", "confidence" } ]
  },
  "document_characteristics": { 
    "estimated_age", "document_condition", "readability_percentage", "quality_issues"
  }
}
```

## 🔍 Quality Metrics

### Document Analysis Outputs

| Metric | Description | Values |
|--------|-------------|--------|
| **Confidence** | How certain the AI is about its classification | 0.0 - 1.0 |
| **Quality** | Overall document quality | poor/fair/good/excellent |
| **Text Density** | Amount of content per page | sparse/moderate/dense |
| **Legibility** | Percentage of readable content | 0-100% |
| **Completeness** | Percentage of cells/fields filled | 0-100% |
| **Consistency** | Data format consistency | Assessment text |

## 🛠️ Troubleshooting

### API Key Issues
- **Error**: "API key not found"
  - Solution: Add `GOOGLE_API_KEY=...` to `.env` file
  - Or paste key directly in sidebar

### Poor Extraction Quality
- **Solutions**:
  - Use higher resolution images (at least 300 DPI)
  - Ensure document is properly lit (no shadows)
  - Crop to focus on document content
  - Avoid tilted/skewed images

### Text Recognition Errors
- **Check**: Quality assessment metrics
- **Try**: Different document type selection
- **Review**: Quality issues listed in analysis

### Export Failures
- **Verify**: Excel file isn't open in another program
- **Check**: Sufficient disk space available
- **Ensure**: API response was successful

## 📈 Performance Tips

1. **Optimize Images**
   - Use clear, high-contrast images
   - 300+ DPI resolution recommended
   - JPG/PNG format preferred

2. **Batch Processing**
   - Process similar document types together
   - Use consistent document size/orientation
   - Group by expected data complexity

3. **Memory Management**
   - Process large batches in multiple sessions
   - Clear history between processing jobs
   - Monitor available system memory

## 🔐 Privacy & Security

- **No Data Storage**: Images processed in-memory only
- **No Cloud Backup**: Results not stored on servers
- **Secure API**: Uses official Google Gemini API
- **Local Processing**: All output generated locally
- **API Key**: Keep in `.env` file, never commit to git

## 📝 Example Use Cases

### Invoice Processing
- Automate expense tracking
- Extract vendor information
- Calculate totals and taxes
- Create standardized records

### Document Digitization
- Convert handwritten letters to digital text
- Preserve historical documents
- Make content searchable
- Archive in standardized formats

### Data Collection
- Extract survey responses
- Digitize handwritten forms
- Compile tabular data
- Aggregate from multiple sources

### Research Support
- Digitize research notes
- Extract citations and references
- Organize literature review
- Create searchable database

## 🚀 Future Enhancements

- [ ] PDF input support
- [ ] Multi-page document handling
- [ ] Real-time preview during processing
- [ ] Custom template support
- [ ] Batch scheduling
- [ ] Database integration
- [ ] API endpoint for external use
- [ ] Mobile app support

## 📞 Support

For issues or questions:
1. Check troubleshooting section
2. Review error messages in app
3. Check document quality metrics
4. Try different document type selection
5. Review data structure examples

## 📜 License

This project is provided as-is for document processing and digitization.

---

**Multi-Document Parser v2.0** | Powered by Google Gemini 2.0 Flash | 2025
