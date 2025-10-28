# SmartTransDoc User Guide

## Table of Contents
1. [Getting Started](#getting-started)
2. [Features](#features)
3. [Using the Application](#using-the-application)
4. [Settings Configuration](#settings-configuration)
5. [Troubleshooting](#troubleshooting)

## Getting Started

### System Requirements
- Python 3.11 or higher
- 4GB RAM minimum (8GB recommended)
- 2GB free disk space
- Internet connection (for translation services)

### Installation

#### Linux/macOS
```bash
# Install Tesseract OCR
# Ubuntu/Debian:
sudo apt-get install tesseract-ocr libtesseract-dev

# macOS:
brew install tesseract

# Run the application
chmod +x run.sh
./run.sh
```

#### Windows
1. Download and install Tesseract OCR from: https://github.com/UB-Mannheim/tesseract/wiki
2. Double-click `run.bat` to start the application

## Features

### OCR Engines

#### Tesseract (Recommended for beginners)
- Fast and reliable
- Supports 100+ languages
- No additional setup required (after system installation)
- Best for: Clear, printed text

#### PaddleOCR
- AI-powered recognition
- Better accuracy for handwritten text
- Supports complex layouts
- First use downloads models (~150MB)
- Best for: Complex documents, mixed languages

### Translation Services

#### None (Default)
- No translation applied
- Outputs OCR text as-is
- Fastest processing

#### OpenAI
- High-quality translations
- Uses Emergent LLM key (universal key)
- Or provide your own OpenAI API key
- Supports 50+ languages
- Best for: Professional documents

#### DeepL
- Professional translation quality
- Requires DeepL API key
- Supports 30+ languages
- Best for: European languages

#### MarianMT
- Offline translation
- No API key required
- Models download automatically
- Good for: Basic translation, no internet

## Using the Application

### Processing a Document

1. **Launch Application**
   - Run `run.sh` (Linux/macOS) or `run.bat` (Windows)
   - Or directly: `python main.py`

2. **Select Document**
   - Click "Browse Files"
   - Choose PDF, JPG, or PNG file
   - Supported: Multi-page PDFs

3. **Configure Settings (Optional)**
   - Click "Settings" button
   - Select OCR engine
   - Choose translation service
   - Enter API keys if needed
   - Click "Save Settings"

4. **Process**
   - Click "Process Document"
   - Choose save location for output
   - Wait for processing (progress shown)
   - Output: Editable DOCX file

5. **View Results**
   - Click "View Documents" to see history
   - Open processed files
   - Access folder locations

### Processing Times

| Document Type | Pages | OCR Engine | Approximate Time |
|---------------|-------|------------|------------------|
| Simple PDF    | 1     | Tesseract  | 5-10 seconds     |
| Simple PDF    | 1     | PaddleOCR  | 15-30 seconds    |
| Complex PDF   | 5     | Tesseract  | 30-60 seconds    |
| Image (JPG)   | 1     | Tesseract  | 3-5 seconds      |

*Note: First-time PaddleOCR use downloads models (~2-5 minutes)*

## Settings Configuration

### OCR Engine Selection

**When to use Tesseract:**
- Clear, printed documents
- Single-language documents
- Fast processing needed
- First-time users

**When to use PaddleOCR:**
- Handwritten text
- Mixed languages
- Complex layouts
- Tables and forms

### Translation Configuration

#### Using Emergent LLM Key (Default for OpenAI)
- No setup required
- Credits deducted from key balance
- Works with OpenAI, Claude, Gemini
- Leave "OpenAI API Key" field empty

#### Using Your Own API Keys

**OpenAI:**
1. Get key from: https://platform.openai.com/api-keys
2. In Settings, enter key in "OpenAI API Key" field
3. Format: `sk-...`

**DeepL:**
1. Sign up at: https://www.deepl.com/pro-api
2. Get free or paid plan
3. In Settings, enter key in "DeepL API Key" field

**MarianMT:**
- No key needed
- Models download on first use
- Stored in `~/.cache/huggingface/`

### Data Storage

Application data stored in `~/.smarttransdoc/`:
- `config.json` - Your preferences
- `jobs.json` - Document history (JSON mode)
- `database.db` - Document history (SQLite mode)

## Troubleshooting

### Common Issues

#### "Tesseract not found" Error

**Linux/macOS:**
```bash
sudo apt-get install tesseract-ocr  # Debian/Ubuntu
brew install tesseract               # macOS
```

**Windows:**
- Install from: https://github.com/UB-Mannheim/tesseract/wiki
- Add to PATH environment variable

#### "PaddleOCR models downloading" (First use)
- Normal behavior
- Takes 2-5 minutes
- Downloads once, cached afterward
- Requires ~150MB disk space

#### "Translation failed" Error

**OpenAI:**
- Check internet connection
- Verify API key (if using custom key)
- Check Emergent LLM key balance

**DeepL:**
- Verify API key is correct
- Check API quota/limits
- Ensure internet connection

**MarianMT:**
- First use downloads models
- Check disk space (~500MB per language pair)
- Ensure internet for initial download

#### Application Won't Start

**Check Python version:**
```bash
python --version  # Should be 3.11+
```

**Reinstall dependencies:**
```bash
pip install -r requirements.txt --force-reinstall
```

**Clear cache:**
```bash
rm -rf ~/.smarttransdoc/
rm -rf __pycache__ gui/__pycache__ core/__pycache__
```

### Performance Tips

1. **For faster processing:**
   - Use Tesseract OCR
   - Disable translation (set to "None")
   - Process smaller files

2. **For better accuracy:**
   - Use PaddleOCR
   - Use higher-quality source images
   - Scan documents at 300 DPI or higher

3. **For offline use:**
   - Use Tesseract OCR
   - Use MarianMT for translation
   - Pre-download MarianMT models

### Getting Help

**Log Files:**
- Check console output for errors
- Enable debug mode: Set `logging.basicConfig(level=logging.DEBUG)`

**Data Location:**
- Config: `~/.smarttransdoc/config.json`
- History: `~/.smarttransdoc/jobs.json`

## Advanced Usage

### Using SQLite Instead of JSON

In `main_window.py`, change:
```python
self.storage = Storage(use_sqlite=True)  # Use SQLite
```

### Customizing Appearance

CustomTkinter supports themes:
```python
ctk.set_appearance_mode("dark")   # "light" or "dark"
ctk.set_default_color_theme("blue")  # "blue", "green", "dark-blue"
```

### Running Headless (CLI Mode)

Create a CLI wrapper:
```python
import asyncio
from core.storage import Storage
from core.document_processor import DocumentProcessor

storage = Storage()
processor = DocumentProcessor(storage)

loop = asyncio.get_event_loop()
result = loop.run_until_complete(
    processor.process_document(
        file_path="input.pdf",
        output_path="output.docx",
        ocr_engine="tesseract",
        translation_service="none"
    )
)
```

## FAQ

**Q: Can I process multiple documents at once?**
A: Currently supports one at a time. Process sequentially.

**Q: What languages are supported?**
A: OCR: 100+ languages. Translation depends on service (see service documentation).

**Q: Is my data private?**
A: Local OCR is private. Translation services send text to their APIs.

**Q: Can I use without internet?**
A: Yes, with Tesseract OCR and no translation (or MarianMT after first download).

**Q: Output format options?**
A: Currently DOCX only. Edit core/document_processor.py for other formats.

**Q: Commercial use allowed?**
A: Check licenses: Tesseract (Apache 2.0), PaddleOCR (Apache 2.0), Translation service ToS.
