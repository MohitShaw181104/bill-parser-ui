# 🔧 Troubleshooting Guide

## Installation Issues

### Issue: "pip command not found"
**Solution:**
```bash
# Windows
python -m pip install --upgrade pip

# macOS/Linux
python3 -m pip install --upgrade pip
```

### Issue: "ModuleNotFoundError: No module named 'streamlit'"
**Solution:**
```bash
# Make sure virtual environment is activated
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Install all requirements
pip install -r requirements.txt
```

### Issue: "Permission denied" when installing
**Solution:**
```bash
# Windows - Run PowerShell as Administrator, then:
pip install -r requirements.txt

# macOS/Linux
sudo pip install -r requirements.txt
```

---

## Configuration Issues

### Issue: "GOOGLE_API_KEY not found"
**Problem:**
```
❌ Google Gemini API key not found. Please set it in .env file or sidebar.
```

**Solution:**

1. Check if `.env` file exists:
   ```bash
   # Windows
   dir .env
   
   # macOS/Linux
   ls -la .env
   ```

2. If missing, copy from example:
   ```bash
   cp .env.example .env  # macOS/Linux
   copy .env.example .env  # Windows PowerShell
   ```

3. Edit `.env` file and add your key:
   ```
   GOOGLE_API_KEY=AIzaSyD...your_actual_key...
   ```

4. Or use the Streamlit sidebar to enter it directly

### Issue: "Invalid API Key"
**Problem:**
```
❌ Error initializing Gemini Service: Invalid API key
```

**Solution:**

1. Verify your API key is valid:
   - Go to https://aistudio.google.com/app/apikey
   - Check if the key is still valid
   - Create a new key if needed

2. Make sure there are no extra spaces:
   ```env
   # ✅ Correct
   GOOGLE_API_KEY=AIzaSyD...
   
   # ❌ Wrong (extra spaces)
   GOOGLE_API_KEY = AIzaSyD...
   ```

3. Check if the key is complete (should be 30+ characters)

### Issue: ".env file not being read"
**Solution:**

1. Ensure `.env` is in the project root directory:
   ```
   bill-parser-ui/
   ├── app.py
   ├── .env  ✅ Should be here
   ├── requirements.txt
   ```

2. Restart the app:
   ```bash
   # Press Ctrl+C to stop
   # Then run again
   streamlit run app.py
   ```

3. Clear Streamlit cache:
   ```bash
   streamlit cache clear
   ```

---

## Runtime Issues

### Issue: "Image upload not working"
**Problem:**
- File uploader shows but won't accept files
- Upload fails silently

**Solution:**

1. Check file size (max 100MB default):
   ```
   ✅ Good: 5MB photo
   ❌ Too large: 500MB video
   ```

2. Use supported formats:
   ```
   ✅ Supported: JPG, PNG, GIF, BMP
   ❌ Not supported: TIFF, WEBP, HEIC
   ```

3. Clear browser cache:
   - Chrome: Ctrl+Shift+Delete
   - Firefox: Ctrl+Shift+Delete
   - Safari: Cmd+Shift+Delete

### Issue: "Parse bill button not responding"
**Problem:**
- Click button but nothing happens
- No loading spinner

**Solution:**

1. Check if API key is set:
   - See sidebar configuration
   - Should show green checkmark if valid

2. Check internet connection:
   ```bash
   ping google.com
   ```

3. Restart the app:
   ```bash
   # Stop: Ctrl+C
   streamlit run app.py
   ```

4. Check for browser issues:
   - Try different browser
   - Clear cache
   - Disable extensions

### Issue: "Parsing takes very long (>30 seconds)"
**Problem:**
- API call hanging
- Timeout waiting for response

**Solution:**

1. Check internet speed:
   ```bash
   # Try a different image first
   # Large images take longer
   ```

2. Try a simpler image:
   - Reduce image size
   - Use clearer text
   - Avoid complex backgrounds

3. Check API status:
   - Visit https://status.cloud.google.com/
   - Verify Google APIs are operational

4. Check rate limiting:
   - Wait 60 seconds
   - Try again
   - Check API quota in Google Cloud Console

---

## Data Extraction Issues

### Issue: "No data extracted from bill"
**Problem:**
```
✅ Bill parsed successfully!
But all fields are empty or "N/A"
```

**Solution:**

1. **Image quality issues:**
   - Image is too blurry → Rescan/retake
   - Text is too small → Zoom in
   - Poor lighting → Retake with better light
   - Handwritten text → Use clearer writing

2. **Image orientation:**
   - Rotate the image to correct angle
   - Ensure text is right-side up
   - Try different orientation

3. **Bill format:**
   - Very non-standard format
   - Custom template Gemini doesn't recognize
   - Try with a different bill

4. **Test image:**
   - Use a clear, printed bill first
   - Then try with handwritten documents

### Issue: "Incorrect data extraction"
**Problem:**
```
Vendor name shows as: "XYZ Company Inc."
Expected: "ABC Company"
```

**Solution:**

1. **Image clarity:**
   - Take a clearer photo
   - Improve lighting
   - Focus on the text area

2. **Image coverage:**
   - Include all vendor details
   - Make sure nothing is cut off
   - Include the entire bill

3. **Validate manually:**
   - Check if extracted data makes sense
   - Edit in Excel before saving
   - Download and review

4. **Different bills:**
   - Try with a different bill image
   - See if pattern is consistent
   - Report if systematic issue

### Issue: "Line items not showing"
**Problem:**
```
✅ Data extracted, but line items tab is empty
No item descriptions, quantities, or prices
```

**Solution:**

1. **Image shows items:**
   - Verify bill has itemized section
   - Check if items are visible in preview
   - Scan the full bill

2. **Item format:**
   - Make sure items are clearly separated
   - Numbers and descriptions are visible
   - No extreme formatting

3. **Try again:**
   - Clear and retry parsing
   - Take a new image with better clarity
   - Focus on items section

---

## Excel Generation Issues

### Issue: "Failed to generate Excel file"
**Problem:**
```
❌ Error generating Excel: [error message]
```

**Solution:**

1. **Disk space:**
   - Check available disk space
   - Free up space if needed
   - Try smaller dataset

2. **Permissions:**
   - Windows: Run as administrator
   - macOS/Linux: Check folder permissions
   - Ensure write access to `output/` folder

3. **File locked:**
   - Close Excel if file is open
   - Delete any temporary files
   - Try again

4. **Restart app:**
   ```bash
   Ctrl+C
   streamlit run app.py
   ```

### Issue: "Download button not working"
**Problem:**
- Click download but file doesn't appear
- Browser download hangs

**Solution:**

1. **Browser settings:**
   - Check browser's download folder
   - Allow pop-ups/downloads for localhost
   - Disable pop-up blockers

2. **File permissions:**
   - Check if Downloads folder is writable
   - Move Downloads folder if locked
   - Try different location

3. **Streamlit issue:**
   - Refresh page (F5)
   - Try incognito/private mode
   - Use different browser

4. **File size:**
   - Excel file should be small (<10MB)
   - If huge, something is wrong
   - Clear session and try again

### Issue: "Excel file corrupted or won't open"
**Problem:**
```
❌ "The file format and extension don't match"
```

**Solution:**

1. **File integrity:**
   - Delete the file
   - Generate again
   - Try different data

2. **Excel version:**
   - Use Microsoft Excel 2010 or newer
   - Or LibreOffice Calc
   - Or Google Sheets

3. **Download again:**
   - Don't interrupt download
   - Wait for completion
   - Check file size

---

## Performance Issues

### Issue: "App is slow"
**Problem:**
- Multiple bills cause lag
- Tab switching is slow

**Solution:**

1. **Clear session:**
   - Click "Clear History" in sidebar
   - Refresh page
   - Start fresh

2. **Memory management:**
   - Process fewer bills at once
   - Download each bill separately
   - Restart app periodically

3. **Streamlit optimization:**
   ```bash
   streamlit run app.py --logger.level=warning
   ```

### Issue: "Multiple tabs crash browser"
**Problem:**
- Streamlit opens many tabs
- Browser becomes unresponsive

**Solution:**

1. **Close extra tabs:**
   - Keep only one bill-parser tab open
   - Close other Streamlit tabs

2. **Restart browser:**
   - Close and reopen browser
   - Clear browser cache
   - Use incognito mode

3. **Simplify:**
   - Process bills one at a time
   - Download results
   - Then process next batch

---

## Network Issues

### Issue: "Network timeout / Connection refused"
**Problem:**
```
❌ Connection refused to Gemini API
```

**Solution:**

1. **Check internet:**
   ```bash
   ping google.com
   ```

2. **Firewall/VPN:**
   - Disable VPN if active
   - Check firewall rules
   - Whitelist Google APIs if needed

3. **DNS:**
   - Try different DNS: 8.8.8.8, 1.1.1.1
   - Restart router
   - Check connection stability

### Issue: "SSL Certificate Error"
**Problem:**
```
❌ SSL: CERTIFICATE_VERIFY_FAILED
```

**Solution:**

1. **Update certificates** (macOS):
   ```bash
   /Applications/Python\ 3.x/Install\ Certificates.command
   ```

2. **Update Python:**
   ```bash
   python -m pip install --upgrade pip
   ```

3. **Restart app:**
   ```bash
   streamlit run app.py
   ```

---

## Validation Script

Run the included validation script to diagnose issues:

```bash
python validate_setup.py
```

This checks:
- ✅ Python version
- ✅ Dependencies installed
- ✅ Project structure
- ✅ Environment configuration
- ✅ API key format
- ✅ Module imports

---

## Getting Help

### Check These First

1. 📖 Read the main [README.md](README.md)
2. ⚡ Try the [QUICKSTART.md](QUICKSTART.md)
3. 🏗️ Review [ARCHITECTURE.md](ARCHITECTURE.md)
4. ⚙️ Check [CONFIG.md](CONFIG.md)

### Debug Steps

1. **Run validation script:**
   ```bash
   python validate_setup.py
   ```

2. **Check logs:**
   - Terminal output for errors
   - Browser console (F12) for client errors

3. **Isolate the issue:**
   - Test with simple image first
   - Try different bills
   - Check each component separately

4. **Clear cache/state:**
   ```bash
   streamlit cache clear
   # And delete .streamlit folder if needed
   ```

### Reporting Issues

When reporting a problem, include:
1. Error message (exact text)
2. Steps to reproduce
3. Environment info:
   ```bash
   python --version
   pip list
   ```
4. Bill image (if possible)
5. Operating system

---

## FAQ

**Q: How do I get a Google Gemini API key?**
A: Visit https://aistudio.google.com/app/apikey and click "Create API Key"

**Q: Is my API key secure?**
A: Yes, never shared or logged. Only sent to Google's official API.

**Q: How much does it cost?**
A: Free tier available. Check pricing at https://ai.google.dev/pricing

**Q: Can I process PDFs?**
A: Currently images only. PDF support coming soon.

**Q: What image formats are supported?**
A: JPG, PNG, GIF, BMP. Size limit 100MB.

**Q: How long does parsing take?**
A: Usually 5-15 seconds depending on image complexity.

**Q: Can I use this offline?**
A: No, requires internet connection to access Gemini API.

**Q: Can I process multiple bills simultaneously?**
A: Yes, upload and parse them sequentially in one session.

**Q: How do I contribute to this project?**
A: Submit issues or pull requests to the GitHub repository.

---

Still stuck? Check the project issues on GitHub or contact support.
