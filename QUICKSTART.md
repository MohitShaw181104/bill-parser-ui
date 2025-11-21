# 🚀 Quick Start Guide

## One-Minute Setup

### Step 1: Navigate to the project
```bash
cd bill-parser-ui
```

### Step 2: Create and activate virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Set up API key
```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your Google Gemini API key
# GOOGLE_API_KEY=your_api_key_here
```

**Don't have an API key?**
1. Go to https://aistudio.google.com/app/apikey
2. Click "Create API Key"
3. Copy and paste it into `.env` file

### Step 5: Run the app
```bash
streamlit run app.py
```

The app will open automatically in your browser at `http://localhost:8501`

---

## Basic Workflow

1. 📤 **Upload** a bill image
2. 🤖 **Click** "Parse Bill with Gemini"
3. 👁️ **Review** the extracted data in tabs
4. 💾 **Download** as Excel file
5. 🔄 **Repeat** for more bills or download batch summary

---

## Supported Image Formats

- JPG / JPEG
- PNG
- GIF
- BMP

## Tips for Best Results

✅ **Good image quality** - Clear, well-lit images work best
✅ **All text visible** - Make sure the entire bill is in the frame
✅ **Reasonable size** - Not too small or pixelated
✅ **Straight angle** - Minimal rotation for better OCR

❌ **Avoid** - Blurry, dark, or partially cut-off images

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "API key not found" | Add `GOOGLE_API_KEY` to `.env` file or use sidebar |
| "No data extracted" | Try a clearer image |
| Streamlit not found | Run `pip install -r requirements.txt` |
| Permission denied | Run as administrator (Windows) or use `sudo` (macOS/Linux) |

---

## Next Steps

- 📚 Read the full [README.md](README.md) for detailed documentation
- 🔧 Customize Excel formatting in `utils/excel_generator.py`
- 🎨 Modify UI styles in `app.py`
- 🔌 Extend with new features!

---

Need help? Check the full README.md or reach out to the project maintainers.
