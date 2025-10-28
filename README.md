# SmartTransDoc - Desktop Edition

A Python desktop application for multilingual OCR and document translation with layout preservation.

## Features

- **Multiple OCR Engines**: PaddleOCR and Tesseract support
- **Translation Services**: OpenAI, DeepL, and MarianMT
- **Layout Preservation**: Maintains original document structure in DOCX output
- **Modern GUI**: Built with CustomTkinter for a professional look
- **Flexible Storage**: JSON or SQLite database options
- **User-Friendly**: Intuitive interface with drag-and-drop support

## Installation

### Prerequisites

- Python 3.11 or higher
- Tesseract OCR (for Tesseract engine)
  - Ubuntu/Debian: `sudo apt-get install tesseract-ocr`
  - macOS: `brew install tesseract`
  - Windows: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)

### Install Dependencies

```bash
cd python_gui_app
pip install -r requirements.txt
```

## Usage

### Run the Application

```bash
python main.py
```

or

```bash
python gui/main_window.py
```

### Using the Application

1. **Upload Document**: Click "Browse Files" to select a PDF or image file
2. **Configure Settings**: Click "Settings" to choose:
   - OCR Engine (Tesseract or PaddleOCR)
   - Translation Service (None, OpenAI, DeepL, or MarianMT)
   - API Keys (if using OpenAI or DeepL)
3. **Process**: Click "Process Document" and choose save location
4. **View Results**: Access processed documents from "View Documents"

## Configuration

Settings are automatically saved to:
- `~/.smarttransdoc/config.json` (preferences)
- `~/.smarttransdoc/jobs.json` (document history)
- `~/.smarttransdoc/database.db` (SQLite option)

## Translation Services

### OpenAI
- Uses Emergent LLM key by default (universal key)
- Or provide your own OpenAI API key
- Model: GPT-4o-mini

### DeepL
- Requires DeepL API key
- Get one at: https://www.deepl.com/pro-api

### MarianMT
- Offline translation (no API key needed)
- Models downloaded automatically on first use

## Architecture

```
python_gui_app/
├── main.py              # Application entry point
├── gui/                 # GUI components
│   ├── main_window.py
│   ├── settings_dialog.py
│   ├── process_dialog.py
│   └── documents_dialog.py
├── core/                # Core logic
│   ├── storage.py        # Data persistence
│   ├── ocr_engine.py     # OCR processing
│   ├── translator.py     # Translation
│   └── document_processor.py  # Main processing
└── requirements.txt    # Dependencies
```

## License

MIT License
