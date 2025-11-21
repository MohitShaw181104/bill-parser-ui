# Configuration Guide

## Streamlit Configuration

Create a `.streamlit/config.toml` file to customize the application appearance and behavior.

### Basic Theme Configuration

```toml
[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"

[client]
showErrorDetails = true
toolbarMode = "viewer"

[logger]
level = "info"

[server]
headless = true
port = 8501
maxUploadSize = 100
```

### Performance Tuning

```toml
[client]
toolbarMode = "minimal"  # Reduces toolbar clutter

[logger]
level = "warning"  # Reduce logging overhead
```

## Advanced Usage

### Custom Gemini Models

To use a different Gemini model, edit `utils/gemini_service.py`:

```python
# Change this line
self.model = genai.GenerativeModel('gemini-2.0-flash')

# To
self.model = genai.GenerativeModel('gemini-pro')  # or other available models
```

### Modify Extraction Prompt

Edit the `parse_bill_image()` method in `utils/gemini_service.py` to customize what data gets extracted:

```python
prompt = """
Your custom extraction instructions here...
"""
```

### Custom Excel Formatting

Modify `utils/excel_generator.py` to change:
- Cell colors and fonts
- Column widths
- Data organization
- Section headers

Example - Change header color:

```python
header_fill = PatternFill(
    start_color="FF5733",  # Your custom hex color
    end_color="FF5733",
    fill_type="solid"
)
```

## Environment Variables

Create a `.env` file with the following options:

```env
# Required
GOOGLE_API_KEY=your_api_key_here

# Optional
DEBUG=false
LOG_LEVEL=info
```

## Deployment

### Streamlit Cloud

1. Push your code to GitHub
2. Go to [Streamlit Cloud](https://streamlit.io/cloud)
3. Click "New app"
4. Select your repository
5. Add secrets in Settings:
   - `GOOGLE_API_KEY` = your_api_key

### Docker Deployment

Create a `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["streamlit", "run", "app.py"]
```

Build and run:

```bash
docker build -t bill-parser .
docker run -p 8501:8501 -e GOOGLE_API_KEY=your_key bill-parser
```

## Performance Optimization

### For Large Batches

1. Increase Streamlit memory:
   ```bash
   streamlit run app.py --logger.level=warning
   ```

2. Clear cache periodically:
   ```bash
   @st.cache_resource
   def get_gemini_service():
       return GeminiService(api_key)
   ```

### Image Compression

Pre-compress images to reduce API costs:

```python
from PIL import Image

img = Image.open('bill.jpg')
img.thumbnail((1920, 1080))
img.save('bill_compressed.jpg', quality=85)
```

## API Rate Limiting

The Gemini API has rate limits. For batch processing:

```python
import time

for bill in bills:
    process_bill(bill)
    time.sleep(1)  # Add 1 second delay between requests
```

## Monitoring and Logging

Enable detailed logging:

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.info("Processing bill...")
```

Check logs:
- Terminal output for development
- Application logs directory for production

---

For more information, see the main [README.md](README.md)
