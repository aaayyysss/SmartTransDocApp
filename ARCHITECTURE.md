# SmartTransDoc Architecture Documentation

## Overview

SmartTransDoc is a Python desktop application for multilingual OCR and document translation. It uses a modular architecture with clear separation between GUI, business logic, and data storage.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface (GUI)                      │
│                      CustomTkinter                            │
├─────────────────────────────────────────────────────────────┤
│  main_window.py  │  settings_dialog.py  │  process_dialog.py │
│                  │  documents_dialog.py │                    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Business Logic Layer                       │
├─────────────────────────────────────────────────────────────┤
│           document_processor.py (Orchestrator)                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ ocr_engine.py│  │translator.py │  │  storage.py  │      │
│  │              │  │              │  │              │      │
│  │ - PaddleOCR  │  │ - OpenAI     │  │ - JSON       │      │
│  │ - Tesseract  │  │ - DeepL      │  │ - SQLite     │      │
│  │              │  │ - MarianMT   │  │              │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Data/External Services                     │
├─────────────────────────────────────────────────────────────┤
│  Config Files     │  External APIs    │  Local Models        │
│  ~/.smarttransdoc │  - OpenAI         │  - PaddleOCR Models  │
│  - config.json    │  - DeepL          │  - MarianMT Models   │
│  - jobs.json      │  - Emergent LLM   │  - Tesseract Data    │
│  - database.db    │                   │                      │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. GUI Layer (gui/)

#### main_window.py
- **Purpose**: Main application window and entry point
- **Responsibilities**:
  - File selection and upload
  - Trigger document processing
  - Navigate to other dialogs
  - Display application features
- **Key Methods**:
  - `browse_file()`: File selection dialog
  - `process_document()`: Initiate processing
  - `open_settings()`: Open settings dialog
  - `open_documents()`: Open documents history

#### settings_dialog.py
- **Purpose**: Configuration management interface
- **Responsibilities**:
  - OCR engine selection
  - Translation service configuration
  - API key management
  - Save/load preferences
- **Key Methods**:
  - `save_settings()`: Persist configuration
  - `on_translation_change()`: Dynamic UI updates

#### process_dialog.py
- **Purpose**: Real-time processing progress display
- **Responsibilities**:
  - Show progress bar
  - Update processing steps
  - Display completion/error messages
  - Provide file access shortcuts
- **Key Methods**:
  - `update_progress()`: Update progress UI
  - `show_completion()`: Success message
  - `show_error()`: Error handling

#### documents_dialog.py
- **Purpose**: Document history viewer
- **Responsibilities**:
  - Display processed documents
  - Show job status
  - Provide file/folder access
  - Refresh history
- **Key Methods**:
  - `load_documents()`: Fetch and display jobs
  - `open_file()`: Open processed document
  - `open_folder()`: Open containing folder

### 2. Core Logic Layer (core/)

#### document_processor.py
- **Purpose**: Main orchestration of document processing
- **Responsibilities**:
  - Coordinate OCR and translation
  - Handle PDF/image conversion
  - Create output DOCX
  - Update job progress
- **Key Methods**:
  - `process_document()`: Main processing pipeline
  - `_create_docx()`: Generate DOCX output
  - `update_progress()`: Progress tracking
- **Processing Pipeline**:
  1. Create job record
  2. Convert PDF to images (if needed)
  3. Perform OCR on each page
  4. Detect language
  5. Translate text (if enabled)
  6. Generate DOCX with layout
  7. Update job status

#### ocr_engine.py
- **Purpose**: Text extraction from images
- **Responsibilities**:
  - Support multiple OCR engines
  - Extract text with coordinates
  - Handle different image formats
- **Supported Engines**:
  - **Tesseract**: Fast, reliable, 100+ languages
  - **PaddleOCR**: AI-powered, better for complex layouts
- **Key Methods**:
  - `extract_text()`: Main extraction method
  - `_tesseract_extract()`: Tesseract implementation
  - `_paddleocr_extract()`: PaddleOCR implementation
- **Output Format**:
  ```python
  {
      'text': str,           # Extracted text
      'box': List[List],     # Coordinates [[x,y], ...]
      'confidence': float    # Recognition confidence
  }
  ```

#### translator.py
- **Purpose**: Text translation services
- **Responsibilities**:
  - Support multiple translation providers
  - Language detection
  - Handle API calls asynchronously
- **Supported Services**:
  - **OpenAI**: GPT-4o-mini via emergentintegrations
  - **DeepL**: Professional translation API
  - **MarianMT**: Offline neural translation
- **Key Methods**:
  - `translate()`: Main translation method
  - `detect_language()`: Language detection
  - Service-specific methods for each provider

#### storage.py
- **Purpose**: Data persistence layer
- **Responsibilities**:
  - Save/load configuration
  - Manage job history
  - Support JSON and SQLite
- **Storage Modes**:
  - **JSON**: Simple file-based storage
  - **SQLite**: Relational database option
- **Data Structures**:
  - Configuration: OCR settings, translation preferences, API keys
  - Jobs: Processing history, status, results
- **Key Methods**:
  - `get_config()` / `save_config()`: Configuration management
  - `get_job()` / `save_job()`: Job management
  - `get_all_jobs()`: History retrieval

## Data Flow

### Document Processing Flow

```
1. User selects file
   │
   ├─> File path stored in memory
   │
2. User clicks "Process"
   │
   ├─> Save dialog for output location
   │
3. Load configuration from storage
   │
   ├─> OCR engine, translation service, API keys
   │
4. Create processing job
   │
   ├─> Assign unique ID
   ├─> Save initial job record
   │
5. Start background thread
   │
   ├─> Create new asyncio event loop
   │
6. DocumentProcessor.process_document()
   │
   ├─> Convert PDF to images (if PDF)
   │   └─> pdf2image library
   │
   ├─> For each image/page:
   │   ├─> Save temporary image
   │   ├─> OCREngine.extract_text()
   │   │   └─> Returns text blocks with coordinates
   │   └─> Update progress (25% → 70%)
   │
   ├─> Detect language (if not specified)
   │   └─> Translator.detect_language()
   │
   ├─> Create DOCX document
   │   ├─> Sort text blocks by position
   │   ├─> Group into lines
   │   ├─> For each line:
   │   │   ├─> Combine text
   │   │   ├─> Translate (if enabled)
   │   │   └─> Add to document
   │   └─> Save DOCX file
   │
   └─> Update job: completed/failed
       └─> Save to storage
```

### Settings Flow

```
1. User opens Settings
   │
   ├─> Load current config from storage
   │
2. User modifies settings
   │
   ├─> OCR engine selection
   ├─> Translation service selection
   └─> API key entry (conditional)
   │
3. User clicks "Save"
   │
   ├─> Validate inputs
   ├─> Create config dictionary
   ├─> Storage.save_config()
   │   ├─> JSON: Update config.json
   │   └─> SQLite: Update config table
   └─> Close dialog
```

## Threading Model

### GUI Thread
- Main application loop (CustomTkinter)
- User interactions
- UI updates via callbacks

### Worker Threads
- Document processing
- Each processing job runs in separate thread
- Uses asyncio for async operations
- Progress updates via thread-safe callbacks

### Thread Safety
- Storage operations are synchronous
- Progress callbacks use `after()` for GUI updates
- No shared mutable state between threads

## Storage Schema

### JSON Mode

**config.json**
```json
{
  "ocr_engine": "tesseract|paddleocr",
  "translation_service": "none|openai|deepl|marianmt",
  "openai_api_key": "sk-...",
  "deepl_api_key": "..."
}
```

**jobs.json**
```json
[
  {
    "id": "uuid",
    "filename": "document.pdf",
    "status": "completed|processing|failed",
    "progress": 100,
    "source_language": "en",
    "target_language": "es",
    "ocr_engine": "tesseract",
    "translation_service": "openai",
    "output_path": "/path/to/output.docx",
    "error_message": null,
    "created_at": "2025-10-28T12:00:00",
    "completed_at": "2025-10-28T12:00:30"
  }
]
```

### SQLite Mode

**config table**
```sql
CREATE TABLE config (
    key TEXT PRIMARY KEY,
    value TEXT
);
```

**jobs table**
```sql
CREATE TABLE jobs (
    id TEXT PRIMARY KEY,
    filename TEXT,
    status TEXT,
    progress INTEGER,
    source_language TEXT,
    target_language TEXT,
    ocr_engine TEXT,
    translation_service TEXT,
    output_path TEXT,
    error_message TEXT,
    created_at TEXT,
    completed_at TEXT
);
```

## Extension Points

### Adding New OCR Engine

1. Add method in `ocr_engine.py`:
```python
async def _new_engine_extract(self, image_path: str):
    # Implementation
    return text_blocks
```

2. Update `extract_text()` to handle new engine
3. Add option to settings UI

### Adding New Translation Service

1. Add method in `translator.py`:
```python
async def _translate_new_service(self, text, source, target):
    # Implementation
    return translated_text
```

2. Update `translate()` method
3. Add option and API key field to settings

### Custom Output Formats

1. Add method in `document_processor.py`:
```python
async def _create_custom_format(self, text_blocks, output_path):
    # Implementation
```

2. Add format option to UI
3. Update processing pipeline

## Error Handling

### Levels
1. **User Input Validation**: UI level checks
2. **Processing Errors**: Try-catch in processor
3. **Service Errors**: Fallback to original text
4. **Storage Errors**: Logging and user notification

### Error Recovery
- OCR failure: Return empty text blocks
- Translation failure: Return original text
- Storage failure: Continue with in-memory data
- Critical errors: Show error dialog, save job as failed

## Performance Considerations

### Optimization Strategies
1. **Async Processing**: All I/O operations async
2. **Threading**: UI remains responsive during processing
3. **Caching**: OCR models cached after first load
4. **Lazy Loading**: Documents loaded on-demand
5. **Progress Updates**: Batched to reduce overhead

### Resource Management
- Temporary files deleted after use
- Large models loaded once, reused
- Background threads properly terminated
- Database connections closed

## Security Considerations

### API Keys
- Stored in user's home directory
- Not included in application package
- Masked in UI (password fields)
- Not logged

### Data Privacy
- All processing local (except translation APIs)
- No telemetry or analytics
- User controls data retention
- Clear data location documented

## Testing Strategy

### Unit Tests
- Core logic (processor, OCR, translator)
- Storage operations (both JSON and SQLite)
- Mock external services

### Integration Tests
- Full processing pipeline
- GUI interactions (if using test framework)
- Storage persistence

### Manual Testing
- Cross-platform compatibility
- Various document types
- Error scenarios
- Performance with large documents

## Deployment

### Distribution Options
1. **Source Code**: Clone and run
2. **Python Package**: PyPI distribution
3. **Executable**: PyInstaller/cx_Freeze
4. **Docker**: Containerized application

### Platform-Specific Considerations
- **Linux**: Tesseract from package manager
- **macOS**: Homebrew dependencies
- **Windows**: Include Tesseract installer
