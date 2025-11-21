# Bill Parser - Architecture & Flow Diagrams

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                      Bill Parser System                             │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                   STREAMLIT UI (app.py)                      │  │
│  │                                                              │  │
│  │  ┌─────────────────────┐        ┌──────────────────────┐   │  │
│  │  │ Image Upload Panel  │        │  Data Preview Tabs   │   │  │
│  │  │  - File uploader    │        │  - Bill Details      │   │  │
│  │  │  - Image preview    │        │  - Vendor Info       │   │  │
│  │  │  - Parse button     │        │  - Customer Info     │   │  │
│  │  │                     │        │  - Line Items        │   │  │
│  │  │ Sidebar Config      │        │  - Summary           │   │  │
│  │  │  - API Key input    │        │  - Payment Info      │   │  │
│  │  │  - Session manager  │        │  - Download buttons  │   │  │
│  │  └─────────────────────┘        └──────────────────────┘   │  │
│  └──────────────────────────────────────────────────────────────┘  │
│           ↓ User Upload & Action                                     │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │        GEMINI SERVICE (utils/gemini_service.py)              │  │
│  │                                                              │  │
│  │  ┌────────────────┐        ┌────────────────────────────┐   │  │
│  │  │ Image Loading  │───────→│ Gemini 2.0 Flash API Call │   │  │
│  │  │  (PIL)         │        │  - Analyze bill           │   │  │
│  │  │                │        │  - Extract JSON response  │   │  │
│  │  │                │        │  - Parse entities         │   │  │
│  │  └────────────────┘        └────────────────────────────┘   │  │
│  │          ↓                            ↓                      │  │
│  │  ┌────────────────────────────────────────────────┐          │  │
│  │  │      JSON Response Processing & Validation     │          │  │
│  │  │  - Extract vendor, customer, bill info        │          │  │
│  │  │  - Parse line items                           │          │  │
│  │  │  - Extract summary (totals, tax)              │          │  │
│  │  │  - Clean numeric values                       │          │  │
│  │  └────────────────────────────────────────────────┘          │  │
│  └──────────────────────────────────────────────────────────────┘  │
│           ↓ Structured Bill Data                                     │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │    EXCEL GENERATOR (utils/excel_generator.py)                │  │
│  │                                                              │  │
│  │  ┌─────────────────────────────────────────────────────┐   │  │
│  │  │  Single Bill Excel (create_bill_excel)             │   │  │
│  │  │  ┌──────────────────────────────────────────────┐   │   │  │
│  │  │  │ 📋 BILL/INVOICE DETAILS                      │   │   │  │
│  │  │  │ ┌──────────────────────────────────────────┐ │   │   │  │
│  │  │  │ │ VENDOR INFORMATION                       │ │   │   │  │
│  │  │  │ │  Name | Address | Phone | Email | Tax ID│ │   │   │  │
│  │  │  │ └──────────────────────────────────────────┘ │   │   │  │
│  │  │  │ ┌──────────────────────────────────────────┐ │   │   │  │
│  │  │  │ │ LINE ITEMS                               │ │   │   │  │
│  │  │  │ │ Item# │ Desc │ Qty │ Unit Price │ Total │ │   │   │  │
│  │  │  │ └──────────────────────────────────────────┘ │   │   │  │
│  │  │  │ ┌──────────────────────────────────────────┐ │   │   │  │
│  │  │  │ │ SUMMARY                                  │ │   │   │  │
│  │  │  │ │ Subtotal | Tax | Discount | Total Amount │ │   │   │  │
│  │  │  │ └──────────────────────────────────────────┘ │   │   │  │
│  │  │  └──────────────────────────────────────────────┘   │   │  │
│  │  └─────────────────────────────────────────────────────┘   │  │
│  │                                                              │  │
│  │  ┌─────────────────────────────────────────────────────┐   │  │
│  │  │  Batch Summary Excel (create_summary_excel)        │   │  │
│  │  │  ┌──────────────────────────────────────────────┐   │   │  │
│  │  │  │ Bill Number │ Vendor │ Date │ Amount │ Status│   │   │  │
│  │  │  │ INV-001     │ ABC    │ 1/15 │ $100   │ Done │   │   │  │
│  │  │  │ INV-002     │ XYZ    │ 1/20 │ $250   │ Done │   │   │  │
│  │  │  └──────────────────────────────────────────────┘   │   │  │
│  │  └─────────────────────────────────────────────────────┘   │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                      ↓ Excel Files                                   │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │              FILE STORAGE & DOWNLOAD                         │  │
│  │                                                              │  │
│  │  📁 bill_20240115_143022.xlsx    ─→ Download to User        │  │
│  │  📁 bills_summary_20240115.xlsx  ─→ Download to User        │  │
│  │                                                              │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagram

```
START
  │
  ├─→ User accesses Streamlit app
  │
  ├─→ Configure API Key (sidebar)
  │   ├─ From environment (.env)
  │   └─ From user input (text input)
  │
  ├─→ Upload Bill Image
  │   ├─ Select file
  │   └─ Preview image
  │
  ├─→ Click "Parse Bill" Button
  │   │
  │   ├─→ GEMINI SERVICE
  │   │   │
  │   │   ├─ Load image with PIL
  │   │   ├─ Create extraction prompt
  │   │   ├─ Send to Gemini 2.0 Flash
  │   │   ├─ Receive JSON response
  │   │   ├─ Parse JSON (handle markdown)
  │   │   └─ Validate data structure
  │   │
  │   ├─→ Store in Session State
  │   │
  │   └─→ Display Success Message
  │
  ├─→ Review Extracted Data
  │   ├─ View in organized tabs
  │   │   ├─ Bill Details tab
  │   │   ├─ Vendor Info tab
  │   │   ├─ Customer Info tab
  │   │   ├─ Line Items tab
  │   │   ├─ Summary tab
  │   │   └─ Payment Info tab
  │   └─ Data displayed in real-time
  │
  ├─→ Generate Excel File
  │   │
  │   ├─→ EXCEL GENERATOR
  │   │   │
  │   │   ├─ Create workbook (openpyxl)
  │   │   ├─ Format header sections
  │   │   ├─ Add vendor information
  │   │   ├─ Add customer information
  │   │   ├─ Add bill details
  │   │   ├─ Add line items (with borders)
  │   │   ├─ Add summary section
  │   │   ├─ Add payment information
  │   │   ├─ Apply professional styling
  │   │   │   ├─ Colors & fonts
  │   │   │   ├─ Borders & alignment
  │   │   │   └─ Column sizing
  │   │   └─ Save to temporary file
  │   │
  │   └─→ Provide Download Button
  │
  ├─→ User Options
  │   ├─ Download Single Bill Excel
  │   ├─ Process More Bills
  │   ├─ View Download All Summary (if multiple)
  │   └─ Clear History
  │
  └─→ END
```

---

## Class Structure Diagram

```
┌────────────────────────────────────────┐
│      GeminiService                     │
├────────────────────────────────────────┤
│ Properties:                            │
│  - model: GenerativeModel              │
│  - api_key: str                        │
├────────────────────────────────────────┤
│ Methods:                               │
│  + __init__(api_key: str)              │
│  + parse_bill_image(path: str) → dict  │
│  + validate_bill_data(data: dict)      │
│  + extract_numeric_value(value: str)   │
└────────────────────────────────────────┘
         │
         │ Uses: google.generativeai
         │       Pillow (PIL)
         └─→ Returns: dict (JSON data)


┌────────────────────────────────────────┐
│     ExcelGenerator                     │
├────────────────────────────────────────┤
│ Properties:                            │
│  - thin_border: Border                 │
├────────────────────────────────────────┤
│ Methods:                               │
│  + create_bill_excel(data, path) → bool│
│  + create_summary_excel(bills, path)   │
│  + _add_section(ws, row, title)        │
│  + _add_key_value_rows(ws, row, data)  │
└────────────────────────────────────────┘
         │
         │ Uses: openpyxl
         │       PatternFill, Font, Border
         └─→ Creates: .xlsx files


┌────────────────────────────────────────┐
│    Streamlit App (app.py)              │
├────────────────────────────────────────┤
│ Components:                            │
│  - File uploader                       │
│  - API key configuration               │
│  - Data preview tabs                   │
│  - Download buttons                    │
│                                        │
│ Uses:                                  │
│  - GeminiService (for parsing)         │
│  - ExcelGenerator (for Excel)          │
│  - Session state (for storage)         │
└────────────────────────────────────────┘
```

---

## Bill Data Structure (JSON)

```json
{
  "vendor_info": {
    "name": "string",
    "address": "string",
    "phone": "string",
    "email": "string",
    "tax_id": "string"
  },
  "customer_info": {
    "name": "string",
    "address": "string",
    "phone": "string",
    "email": "string"
  },
  "bill_details": {
    "bill_number": "string",
    "bill_date": "string",
    "due_date": "string",
    "bill_period": "string"
  },
  "line_items": [
    {
      "item_number": number,
      "description": "string",
      "quantity": "string",
      "unit_price": "string",
      "total": "string"
    }
  ],
  "summary": {
    "subtotal": "string",
    "tax": "string",
    "tax_rate": "string",
    "discount": "string",
    "total_amount": "string",
    "currency": "string"
  },
  "payment_info": {
    "payment_method": "string",
    "bank_details": "string",
    "reference_number": "string"
  },
  "notes": "string"
}
```

---

## Processing Timeline

```
User Action              Time         System Process
────────────────────────────────────────────────────────
Upload Image             T+0s         Save temporarily
                                      
Parse Button Click       T+0s         Initialize Gemini
                         T+1-2s       Send image to API
                         T+3-10s      Gemini processing
                         T+11-15s     Parse response
                         T+15-16s     Validate data
Display Preview          T+16s        Show in tabs
                                      
Generate Excel           T+17s        Format workbook
                         T+17-20s     Apply styles
                         T+20-21s     Save file
Download Button Ready    T+21s        User can download
```

---

## API Interaction Diagram

```
Streamlit App
     │
     ├─ Load .env (python-dotenv)
     │
     ├─ Get GOOGLE_API_KEY
     │
     ├─→ Initialize genai (google-generativeai)
     │   │
     │   ├─ Configure API
     │   │
     │   └─ Load Gemini 2.0 Flash model
     │
     ├─→ Load Image (PIL/Pillow)
     │
     ├─→ HTTP Request to Google
     │   │
     │   ├─ Endpoint: Google Gemini API
     │   ├─ Method: generate_content()
     │   ├─ Payload: Image + Prompt
     │   │
     │   └─→ Google API Response
     │       │
     │       └─ JSON with extracted data
     │
     ├─ Parse Response
     │
     ├─ Store in Memory
     │
     ├─→ Generate Excel (openpyxl)
     │
     └─ User Downloads File
```

---

## Error Handling Flow

```
Process Bill Image
        │
        ├─→ Try:
        │   ├─ Load image with PIL
        │   ├─ Validate image format
        │   ├─ Send to Gemini
        │   ├─ Parse JSON response
        │   └─ Validate data
        │
        ├─→ Except (JSONDecodeError):
        │   └─→ Return error dict
        │       └─→ Display: "Failed to parse JSON"
        │
        ├─→ Except (API Error):
        │   └─→ Return error dict
        │       └─→ Display: "API Error: ..."
        │
        ├─→ Except (File Error):
        │   └─→ Return error dict
        │       └─→ Display: "Failed to process image"
        │
        └─→ Validate Bill Data
            ├─ Check for essential fields
            ├─ Check for data consistency
            └─→ Return (is_valid, message)
```

---

This architecture provides:
- **Modularity**: Separate components for UI, API, and Excel
- **Scalability**: Easy to add new features
- **Reliability**: Error handling at each stage
- **Maintainability**: Clear separation of concerns
- **Performance**: Efficient data processing pipeline
