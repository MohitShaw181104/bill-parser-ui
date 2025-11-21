# Bill Parser UI - Project Structure & Setup Summary

## 📁 Project Location
```
c:\Users\Mohit Shaw\Project\bill-parser-ui
```

This is a **completely separate project** from the main Automated-scoring-of-handwritten-test-papers folder.

---

## 📂 Directory Structure

```
bill-parser-ui/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── .env.example                    # Example environment configuration
├── .gitignore                      # Git ignore rules
├── README.md                       # Complete documentation
├── QUICKSTART.md                   # Quick start guide
├── CONFIG.md                       # Advanced configuration guide
├── utils/
│   ├── __init__.py                # Package marker
│   ├── gemini_service.py          # Google Gemini API integration
│   └── excel_generator.py         # Excel file generation with formatting
├── uploads/                       # Directory for temporary uploads
└── output/                        # Directory for generated Excel files
```

---

## 🔧 Core Components

### 1. **app.py** - Streamlit UI
- Image upload interface
- API key configuration
- Bill parsing trigger
- Data preview with organized tabs
- Excel download functionality
- Session management for batch processing

### 2. **gemini_service.py** - Gemini Integration
- Initializes Google Generative AI client
- `parse_bill_image()` - Parses bill images using Gemini 2.0 Flash
- `validate_bill_data()` - Validates extracted data
- `extract_numeric_value()` - Cleans and converts currency values
- Handles JSON parsing with markdown cleanup

**Extracts:**
- Vendor information (name, address, contact, tax ID)
- Customer information
- Bill details (number, date, due date, period)
- Line items (description, quantity, prices)
- Summary (subtotal, tax, discount, total, currency)
- Payment information
- Notes and terms

### 3. **excel_generator.py** - Excel File Creation
- `create_bill_excel()` - Creates formatted Excel for single bill
- `create_summary_excel()` - Creates batch summary report
- Professional styling with colors, fonts, borders
- Automatic section organization
- Responsive column sizing
- Data validation and formatting

---

## 📋 Dependencies (requirements.txt)

```
streamlit==1.28.1              # Web UI framework
google-generativeai==0.3.0     # Google Gemini API client
openpyxl==3.10.10              # Excel file manipulation
Pillow==10.0.0                 # Image processing
python-dotenv==1.0.0           # Environment variable management
requests==2.31.0               # HTTP library
```

---

## ⚙️ Configuration

### Environment Setup (.env)
```
GOOGLE_API_KEY=your_google_gemini_api_key_here
```

### Get API Key
1. Visit: https://aistudio.google.com/app/apikey
2. Click "Create API Key"
3. Copy and paste into `.env` file

---

## 🚀 Quick Start

### Installation (5 minutes)

```bash
# Navigate to project
cd bill-parser-ui

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure API key
copy .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

### Run Application

```bash
streamlit run app.py
```

Browser will open at: `http://localhost:8501`

---

## 🎯 Features

✅ **Image Upload** - Support JPG, PNG, GIF, BMP formats
✅ **AI Parsing** - Google Gemini 2.0 Flash for intelligent extraction
✅ **Data Extraction** - Vendor, customer, bill, items, summary, payment info
✅ **Excel Generation** - Professional formatted spreadsheets
✅ **Batch Processing** - Process multiple bills in one session
✅ **Session Management** - Keep parsed bills in memory
✅ **Download Options** - Single bill or batch summary Excel files

---

## 📊 Data Extraction Example

**Input:** Bill image
```
┌─────────────────────────┐
│ INVOICE FROM ABC Corp   │
│ Bill #: INV-001         │
│ Date: 2024-01-15        │
│ Items: Widget x2 @ $50  │
│ Total: $100.00          │
└─────────────────────────┘
```

**Output:** Structured JSON → Excel File
```
Vendor Info:
  Name: ABC Corp
  
Bill Details:
  Number: INV-001
  Date: 2024-01-15
  
Line Items:
  Description: Widget
  Quantity: 2
  Unit Price: $50
  Total: $100
  
Summary:
  Total Amount: $100.00
```

---

## 💾 Output Files

### Single Bill Excel
Generated as: `bill_YYYYMMDD_HHMMSS.xlsx`
Contains:
- All extracted bill information
- Professional formatting with colors
- Organized by sections

### Batch Summary Excel
Generated as: `bills_summary_YYYYMMDD_HHMMSS.xlsx`
Contains:
- Summary table of all bills
- Bill number, vendor, date, amount
- Quick overview for multiple bills

---

## 🔐 Security Features

- API keys never permanently stored
- Images deleted after processing
- All processing in-memory
- No data persistence (except downloads)
- Uses official Google APIs only

---

## 🎨 User Interface

### Layout
- **Left Column**: Image upload and processing
- **Right Column**: Data preview with tabs
- **Sidebar**: Configuration and API key management
- **Tabs**: Bill Details, Vendor, Customer, Items, Summary, Payment

### Features
- Progress indicators
- Success/error messages
- Data validation feedback
- Session bill counter
- Clear history button

---

## 📚 Documentation Files

1. **README.md** - Complete feature documentation, troubleshooting, and usage guide
2. **QUICKSTART.md** - 5-minute setup and basic usage
3. **CONFIG.md** - Advanced configuration, deployment, and optimization

---

## 🛠️ Development

### Modify Data Extraction
Edit `gemini_service.py` > `parse_bill_image()` method

### Customize Excel Format
Edit `excel_generator.py` > styling sections (colors, fonts, borders)

### Change UI Layout
Edit `app.py` > Streamlit components

### Add New Features
1. Extend Gemini prompt for new fields
2. Add new Excel columns/sections
3. Create new UI tabs/sections

---

## 🔄 Workflow

```
User Upload
    ↓
Image Upload Interface (app.py)
    ↓
Gemini Service (gemini_service.py)
    ├─ Load image with Pillow
    ├─ Send to Gemini 2.0 Flash
    ├─ Parse JSON response
    └─ Validate extracted data
    ↓
Display Preview (app.py)
    └─ Show in organized tabs
    ↓
Excel Generator (excel_generator.py)
    ├─ Format data
    ├─ Apply styling
    └─ Generate XLSX
    ↓
User Download
    └─ Excel file saved
```

---

## 📞 Support

### Common Issues

| Issue | Solution |
|-------|----------|
| "Import streamlit not found" | Run `pip install -r requirements.txt` |
| "API key not found" | Add `GOOGLE_API_KEY` to `.env` file |
| "API quota exceeded" | Wait for quota reset or upgrade plan |
| "No data extracted" | Try clearer bill image |

### Resources
- Google Gemini API: https://ai.google.dev/docs
- Streamlit: https://docs.streamlit.io/
- Python: https://python.org/

---

## ✨ Next Steps

1. ✅ Install dependencies
2. ✅ Add Google API key to `.env`
3. ✅ Run `streamlit run app.py`
4. ✅ Upload a bill image
5. ✅ Click parse and review results
6. ✅ Download as Excel

---

## 📝 Notes

- This project is **separate** from the main handwritten test papers project
- Each bill is processed independently
- Session data is kept in memory (clears on app restart)
- Excel files are generated on-demand without permanent storage
- Can be deployed to Streamlit Cloud for production use

---

**Bill Parser v1.0** | Powered by Google Gemini 2.0 Flash AI
**Created:** November 2024 | **Status:** Ready to Deploy
