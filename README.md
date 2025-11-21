# Bill Parser - AI-Powered Document Processing

A powerful Streamlit application that uses **Google Gemini 2.0 Flash** AI to automatically parse handwritten bills, invoices, and documents, extracting all relevant information and generating formatted Excel files.

## 🌟 Features

- **📤 Image Upload**: Support for multiple image formats (JPG, PNG, GIF, BMP)
- **🤖 AI-Powered Parsing**: Uses Google Gemini 2.0 Flash for intelligent document analysis
- **📊 Data Extraction**: Automatically extracts:
  - Vendor information (name, address, contact details, tax ID)
  - Customer information
  - Bill details (bill number, dates, billing period)
  - Line items (description, quantity, unit price, totals)
  - Summary information (subtotal, tax, discounts, total amount)
  - Payment information (payment method, bank details)
  - Additional notes and terms

- **📥 Excel Generation**: Creates beautifully formatted Excel files with:
  - Color-coded sections
  - Professional styling
  - All extracted data organized by category
  - Support for single bill or summary reports

- **📋 Batch Processing**: Process multiple bills and download a summary report
- **🔄 Session Management**: Keep track of parsed bills during your session
- **💾 Easy Downloads**: One-click downloads for individual bills or batch summaries

## 📋 Requirements

- Python 3.8 or higher
- Google Gemini API key
- Internet connection

## 🚀 Installation

### 1. Clone or Navigate to Project

```bash
cd bill-parser-ui
```

### 2. Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up API Key

#### Option A: Using .env File (Recommended)

1. Rename `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your Google Gemini API key:
   ```
   GOOGLE_API_KEY=your_api_key_here
   ```

#### Option B: Using Streamlit Sidebar

You can also enter the API key directly in the application's sidebar on each run.

### 5. Get Your API Key

1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Click "Create API Key"
3. Copy the generated API key
4. Add it to `.env` file or enter it in the app sidebar

## 💻 Usage

### Running the Application

```bash
streamlit run app.py
```

The application will open in your default browser at `http://localhost:8501`

### How to Use

1. **Upload an Image**:
   - Click on the file uploader in the left column
   - Select an image of a bill, invoice, or handwritten document
   - The image preview will appear

2. **Parse the Bill**:
   - Click the "🔍 Parse Bill with Gemini" button
   - Wait for the AI to analyze and extract information
   - You'll see a success message when complete

3. **Review Extracted Data**:
   - View the parsed information in organized tabs
   - Tabs include: Bill Details, Vendor Info, Customer Info, Line Items, Summary, and Payment Info

4. **Download Results**:
   - Click "📥 Download Current Bill as Excel" to save as an Excel file
   - For multiple bills, click "📥 Download All Bills Summary" for a summary report

5. **Process More Bills**:
   - Repeat the process for additional bills
   - All bills are kept in the session for batch processing

## 📁 Project Structure

```
bill-parser-ui/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── .env.example                    # Example environment file
├── .gitignore                      # Git ignore rules
├── README.md                       # This file
├── utils/
│   ├── __init__.py
│   ├── gemini_service.py          # Google Gemini API integration
│   └── excel_generator.py         # Excel file generation
├── uploads/                       # Temporary upload storage
└── output/                        # Generated Excel files
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file with:

```env
# Google Gemini API Key (required)
GOOGLE_API_KEY=your_api_key_here
```

### Streamlit Configuration

You can customize Streamlit settings by creating a `.streamlit/config.toml` file:

```toml
[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"

[server]
maxUploadSize = 100
```

## 📊 Supported Data Extraction

### Vendor Information
- Company name
- Address
- Phone number
- Email address
- Tax ID / VAT number

### Customer Information
- Name
- Address
- Phone number
- Email address

### Bill Details
- Bill/Invoice number
- Bill date
- Due date
- Billing period

### Line Items
- Item description
- Quantity
- Unit price
- Total price

### Summary
- Subtotal
- Tax rate and amount
- Discounts
- Total amount
- Currency

### Payment Information
- Payment method
- Bank details
- Reference numbers
- Notes and terms

## 🐛 Troubleshooting

### API Key Issues

**Error: "API key not found"**
- Make sure your `.env` file exists and contains `GOOGLE_API_KEY=your_key`
- Or enter the API key in the Streamlit sidebar
- Make sure the key is valid and has access to Gemini API

**Error: "API quota exceeded"**
- You've exceeded your daily API quota
- Wait for the quota to reset or upgrade your plan

### Image Processing Issues

**Error: "Failed to process image"**
- Make sure the image is clear and readable
- Try with a different image format
- Ensure the image file is not corrupted

**No data extracted**
- The document might be too blurry or unclear
- Try rotating the image
- Ensure all text is visible in the image

### Excel Generation Issues

**Error: "Failed to generate Excel file"**
- Check if you have write permissions in the `output/` directory
- Ensure you have enough disk space
- Try running as administrator (Windows)

## 🔐 Security

- API keys are never stored permanently or logged
- Images are processed and deleted immediately after use
- All data processing happens in-memory
- No data is sent anywhere except to Google's Gemini API

## 📈 Performance

- **Processing Time**: 5-15 seconds per bill (depending on image complexity and API response)
- **Supported Image Sizes**: Up to 100MB (Streamlit default limit)
- **Batch Processing**: Can process multiple bills sequentially

## 🛠️ Development

### Project Structure Details

**gemini_service.py**:
- Handles all communication with Google Gemini API
- Parses bill images and extracts data
- Validates extracted data
- Handles numeric value extraction

**excel_generator.py**:
- Creates formatted Excel workbooks
- Applies professional styling and formatting
- Supports both single bill and batch summary formats
- Uses openpyxl library for Excel manipulation

**app.py**:
- Streamlit UI components
- Session state management
- File upload handling
- Download functionality

### Adding New Features

To extend this application:

1. Add new extraction fields in the Gemini prompt (gemini_service.py)
2. Update Excel formatting in excel_generator.py
3. Add new UI components in app.py
4. Test with sample bills

## 📝 License

This project is part of the Automated Scoring of Handwritten Test Papers project.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## 📞 Support

For issues or questions:
1. Check the Troubleshooting section
2. Review the code comments
3. Check Google Gemini API documentation
4. Open an issue in the repository

## 🎯 Future Enhancements

- [ ] Support for PDF documents
- [ ] OCR for handwritten text with better accuracy
- [ ] Multi-language support
- [ ] Database integration for storing bills
- [ ] Advanced filtering and search
- [ ] Email integration for bill distribution
- [ ] Budget tracking and analytics
- [ ] Integration with accounting software

## 📚 Resources

- [Google Gemini API Documentation](https://ai.google.dev/docs)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [OpenPyXL Documentation](https://openpyxl.readthedocs.io/)
- [Python Pillow Documentation](https://pillow.readthedocs.io/)

---

**Bill Parser v1.0** | Powered by Google Gemini 2.0 Flash
