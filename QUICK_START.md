# 🚀 Quick Start Guide - Multi-Document Parser v2.0

## 5-Minute Setup

### Step 1: Install Requirements
```bash
pip install -r requirements.txt
```

### Step 2: Get API Key
1. Go to https://aistudio.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key

### Step 3: Configure
Create `.env` file in project root:
```
GOOGLE_API_KEY=your_key_here
```

### Step 4: Run
```bash
streamlit run app.py
```

Open `http://localhost:8501`

---

## Document Type Quick Reference

### 📄 Bill/Invoice
**When to use**: Receipts, invoices, bills
**What you get**: Vendor info, line items, totals, payments
**Example**: Restaurant receipt → Digital expense record

### 📝 Handwritten Paragraph  
**When to use**: Essays, letters, notes
**What you get**: Full text, paragraphs, word count, dates/numbers
**Example**: Handwritten letter → Searchable document

### 📊 Handwritten Table
**When to use**: Spreadsheets, records, columns/rows
**What you get**: Excel file with headers, data, quality metrics
**Example**: Score table → Digital spreadsheet

### 📋 Handwritten Notes
**When to use**: Quick notes, annotations, brainstorming
**What you get**: Structured content, topics, key points
**Example**: Meeting notes → Organized summary

### 📚 Old Document
**When to use**: Aged papers, faded text, archives
**What you get**: Digitized content, quality assessment, sections
**Example**: Historical letter → Preserved digital copy

---

## Basic Workflow (2 minutes)

1. **Click**: "📤 Upload Document Image"
2. **Select**: Any JPG/PNG/GIF/BMP file
3. **Choose**: Document type (or use auto-detect)
4. **Click**: "🔍 Parse Document with Gemini"
5. **Wait**: 30-60 seconds for processing
6. **View**: Results in organized tabs
7. **Download**: As Excel with "📥 Download as Excel"

---

## Tips for Best Results

✅ **DO:**
- Use clear, well-lit images
- Ensure text is readable (300+ DPI)
- Keep documents straight/not skewed
- Focus on document content only

❌ **DON'T:**
- Use blurry or dark images
- Include backgrounds/multiple items
- Tilt or rotate documents
- Use very small or light text

---

## Supported File Formats

| Format | Supported | Notes |
|--------|-----------|-------|
| JPG    | ✅ Yes | Recommended |
| PNG    | ✅ Yes | Best for quality |
| GIF    | ✅ Yes | Works well |
| BMP    | ✅ Yes | Large file size |
| PDF    | ❌ No | Convert to image first |
| TIFF   | ❌ No | Convert to PNG/JPG |

---

## Output Examples

### Bill Processing
```
Input: Photo of restaurant receipt
Output: 
  - Vendor: Restaurant name, address, phone
  - Items: Description, price, qty
  - Total: Subtotal, tax, final amount
  - Payment: Method, reference number
Format: Formatted Excel file
```

### Table Processing
```
Input: Photo of handwritten inventory list
Output:
  - Headers: Item, Qty, Price, Date
  - Rows: All data extracted and aligned
  - Analysis: Columns detected, rows verified
Format: Excel spreadsheet ready to use
```

### Document Processing
```
Input: Photo of old letter
Output:
  - Full text digitized
  - Readable sections identified
  - Quality assessment
  - Age estimate
Format: Organized Excel document
```

---

## Troubleshooting Quick Answers

| Problem | Solution |
|---------|----------|
| "API key not found" | Add to .env: `GOOGLE_API_KEY=your_key` |
| Poor text extraction | Use higher resolution image, better lighting |
| Wrong document type | Disable auto-detect, manually select type |
| Slow processing | Normal - large images take 60+ seconds |
| File won't download | Close file if open in Excel, try again |

---

## Common Questions

**Q: Can I process multiple pages?**
A: Upload each page separately, then batch download

**Q: What file sizes work?**
A: Up to 25MB recommended (Gemini API limit)

**Q: How accurate is handwriting extraction?**
A: 85-95% depending on handwriting clarity and image quality

**Q: Can I use with other languages?**
A: Yes! Auto-detects and processes many languages

**Q: Is my data stored?**
A: No. Processed in-memory only, not stored anywhere

**Q: Can I automate this?**
A: Yes, run via Python scripts using the utility classes

---

## Next Steps

1. **Try**: Process your first document
2. **Explore**: Different document types
3. **Batch**: Process multiple documents
4. **Export**: Download Excel results
5. **Integrate**: Use utils in your own code

---

## Module Usage in Your Code

```python
from utils.gemini_service import GeminiService
from utils.excel_generator import ExcelGenerator
from utils.document_analyzer import DocumentAnalyzer

# Initialize
api_key = "your_key"
gemini = GeminiService(api_key)
analyzer = DocumentAnalyzer(api_key)
excel_gen = ExcelGenerator()

# Process
analysis = analyzer.detect_document_type("image.jpg")
data = gemini.parse_document("image.jpg", analysis['document_type'])

# Export
excel_gen.create_document_excel(data, "output.xlsx")
```

---

**Ready to process your first document? Start with an upload! 🎉**

For detailed documentation, see: `ENHANCED_FEATURES.md`
