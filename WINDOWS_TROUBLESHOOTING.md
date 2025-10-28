# Windows Troubleshooting Guide - SmartTransDoc

## Quick Fixes for Common Windows Errors

### Error 1: "tesseract is not installed or it's not in your PATH"

**Problem**: Tesseract OCR is not installed or not accessible.

**Solution**:

1. **Download Tesseract Installer**
   - Visit: https://github.com/UB-Mannheim/tesseract/wiki
   - Download: `tesseract-ocr-w64-setup-5.3.x.exe` (latest version)

2. **Install Tesseract**
   - Run the installer
   - **IMPORTANT**: During installation, check "Add to PATH" option
   - Default install location: `C:\Program Files\Tesseract-OCR\`

3. **Verify Installation**
   ```cmd
   tesseract --version
   ```
   Should show: `tesseract 5.x.x`

4. **If Still Not Working - Manually Add to PATH**:
   - Open "Environment Variables" (Search in Windows)
   - Under "System Variables", find "Path"
   - Click "Edit" → "New"
   - Add: `C:\Program Files\Tesseract-OCR`
   - Click "OK" on all dialogs
   - **Restart your terminal/command prompt**

---

### Error 2: "[WinError 32] The process cannot access the file"

**Problem**: Windows file locking - file is being used by another process.

**Solution**: This has been fixed in the latest version. Make sure you have the updated files:
- `core/document_processor.py` - Now includes `_safe_delete_file()` method
- Files are properly closed before deletion
- Retry mechanism added for file deletion

**If issue persists**:
1. Close any file viewers (Adobe, Image viewers, etc.)
2. Try processing again
3. Check if temp files exist in your document folder and delete manually

---

### Error 3: "NameError: free variable 'ex' referenced before assignment"

**Problem**: Exception handling bug in lambda function.

**Solution**: This has been fixed in the updated `gui/main_window.py`. 

**To update**:
1. Replace your `gui/main_window.py` with the fixed version
2. The error is now captured correctly in a variable before the lambda

---

### Error 4: "ModuleNotFoundError: No module named 'X'"

**Problem**: Missing Python dependencies.

**Solution**:
```cmd
cd SmartTransDocApp
pip install -r requirements.txt
```

**If specific modules are missing**:
```cmd
pip install customtkinter pillow pytesseract python-docx pdf2image langdetect
```

---

### Error 5: "Unable to get page count. Is poppler installed?"

**Problem**: PDF processing requires poppler (for pdf2image library).

**Solution**:

1. **Download Poppler for Windows**:
   - Visit: https://github.com/oschwartz10612/poppler-windows/releases/
   - Download: `Release-XX.XX.X-0.zip` (latest)

2. **Extract Poppler**:
   - Extract to: `C:\poppler`
   - You should have: `C:\poppler\Library\bin\`

3. **Add to PATH**:
   - Open "Environment Variables"
   - Under "System Variables", find "Path"
   - Click "Edit" → "New"
   - Add: `C:\poppler\Library\bin`
   - Click "OK" and restart terminal

4. **Verify**:
   ```cmd
   pdftoppm -v
   ```

---

## Installation Checklist for Windows

### 1. Python Installation
```cmd
python --version
```
Should show: Python 3.10 or higher

### 2. Install Dependencies
```cmd
cd path\to\SmartTransDocApp
pip install -r requirements.txt
```

### 3. Install Tesseract OCR
- Download from: https://github.com/UB-Mannheim/tesseract/wiki
- Install with "Add to PATH" option checked
- Verify: `tesseract --version`

### 4. Install Poppler (for PDF support)
- Download from: https://github.com/oschwartz10612/poppler-windows/releases/
- Extract to `C:\poppler`
- Add `C:\poppler\Library\bin` to PATH
- Verify: `pdftoppm -v`

### 5. Run the Application
```cmd
python main.py
```

---

## Configuration for Windows

### Recommended Settings

1. **OCR Engine**: Start with `tesseract` (lighter, easier to setup)
2. **Translation Service**: `none` (faster) or `openai` if you have API key
3. **File Location**: Save to Desktop or Documents folder

### Performance Tips

1. **For faster processing**:
   - Use Tesseract (not PaddleOCR)
   - Disable translation
   - Process smaller files first

2. **For better results**:
   - Use high-quality scans (300 DPI)
   - Ensure good lighting in scanned documents
   - Use PaddleOCR for complex layouts (after installing: `pip install paddleocr paddlepaddle`)

---

## Common Questions

### Q: Do I need admin rights?
A: Yes, for installing Tesseract and Poppler. But running the app doesn't require admin rights.

### Q: Can I use PaddleOCR on Windows?
A: Yes, but it requires more setup:
```cmd
pip install paddleocr paddlepaddle
```
First run will download ~150MB of models (takes 2-5 minutes).

### Q: Where are my processed documents?
A: You choose the location when processing. Check the "View Documents" section in the app to see the history and file locations.

### Q: The app is slow/freezes during processing
A: This is normal during OCR processing. The UI will update with progress. For large PDFs (>10 pages), it may take several minutes.

### Q: Can I process multiple files at once?
A: Currently, process one file at a time. Processing multiple files simultaneously may cause resource issues.

---

## Getting Help

### Debug Mode

To see detailed error messages:

1. Run from command prompt:
```cmd
python main.py
```

2. Check the console output for detailed error messages

### Log Files

Application logs are printed to the console. To save logs:
```cmd
python main.py > app_log.txt 2>&1
```

### Common Error Messages

| Error | Meaning | Fix |
|-------|---------|-----|
| "tesseract is not installed" | Tesseract not found | Install Tesseract and add to PATH |
| "poppler not found" | PDF processing library missing | Install Poppler and add to PATH |
| "Module not found" | Missing Python package | `pip install <package>` |
| "WinError 32" | File locking issue | Ensure no other programs are using the file |
| "Memory error" | Out of memory | Process smaller files, close other programs |

---

## Firewall/Antivirus Issues

If the app won't start or network requests fail:

1. **Allow Python in Firewall**:
   - Windows Defender → Firewall → Allow an app
   - Find Python and check both Private and Public networks

2. **Antivirus Exclusion**:
   - Add the SmartTransDocApp folder to exclusions
   - Add Python installation folder to exclusions

---

## Uninstallation

To completely remove:

1. **Delete Application Folder**:
   ```cmd
   rmdir /s SmartTransDocApp
   ```

2. **Delete User Data**:
   - Location: `C:\Users\<YourUsername>\.smarttransdoc\`
   - Contains: config.json, jobs.json, database.db
   - Delete this folder to remove all settings and history

3. **Optional - Remove System Tools**:
   - Uninstall Tesseract via Windows Apps & Features
   - Delete Poppler folder: `C:\poppler\`
   - Remove from PATH if desired

---

## Performance Optimization

### For Low-End Computers

1. **Use Tesseract only** (not PaddleOCR)
2. **Disable translation** (set to "none")
3. **Process small files** (< 5 pages)
4. **Close other applications** during processing

### For Better Quality

1. **Scan documents at 300 DPI** or higher
2. **Use color scans** for better text recognition
3. **Ensure good lighting** and contrast
4. **Use PaddleOCR** for handwritten or complex layouts
5. **Enable translation** with OpenAI for best results

---

## Still Having Issues?

1. Make sure you have the latest version of the files
2. Check that all dependencies are installed: `pip list`
3. Try running with a simple test image first
4. Check Windows Event Viewer for system-level errors
5. Try running as Administrator (right-click → Run as administrator)

---

## Quick Start (TL;DR)

```cmd
# 1. Install Tesseract (with PATH option)
# Download from: https://github.com/UB-Mannheim/tesseract/wiki

# 2. Install Poppler
# Download from: https://github.com/oschwartz10612/poppler-windows/releases/
# Extract to C:\poppler and add C:\poppler\Library\bin to PATH

# 3. Install Python dependencies
cd SmartTransDocApp
pip install -r requirements.txt

# 4. Run the app
python main.py

# 5. In app: Settings → Set OCR Engine to "tesseract"
# 6. Browse file, choose save location, click Process
```
