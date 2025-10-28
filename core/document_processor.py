import asyncio
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Callable
import logging
import os
import time
from pdf2image import convert_from_path
from PIL import Image
from docx import Document
from docx.shared import Pt

from .ocr_engine import OCREngine
from .translator import Translator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Main document processing logic"""
    
    def __init__(self, storage, progress_callback: Optional[Callable] = None):
        self.storage = storage
        self.progress_callback = progress_callback
    
    def update_progress(self, job_id: str, progress: int, status: str = None):
        """Update job progress"""
        job = self.storage.get_job(job_id)
        if job:
            job['progress'] = progress
            if status:
                job['status'] = status
            self.storage.save_job(job)
            
            if self.progress_callback:
                self.progress_callback(job)
    
    def _safe_delete_file(self, file_path: Path, max_retries=3):
        """Safely delete a file with retries (Windows file locking workaround)"""
        for attempt in range(max_retries):
            try:
                if file_path.exists():
                    # Ensure file is not in use
                    time.sleep(0.1)
                    file_path.unlink()
                    return True
            except Exception as e:
                if attempt < max_retries - 1:
                    logger.warning(f"Failed to delete {file_path}, retrying... ({attempt + 1}/{max_retries})")
                    time.sleep(0.5)
                else:
                    logger.error(f"Could not delete {file_path}: {e}")
                    return False
        return False
    
    async def process_document(
        self,
        file_path: str,
        output_path: str,
        ocr_engine: str = 'tesseract',
        translation_service: str = 'none',
        source_language: Optional[str] = None,
        target_language: Optional[str] = None,
        api_key: Optional[str] = None
    ) -> Dict:
        """Process document with OCR and optional translation"""
        
        job_id = str(uuid.uuid4())
        job = {
            'id': job_id,
            'filename': Path(file_path).name,
            'status': 'processing',
            'progress': 0,
            'source_language': source_language,
            'target_language': target_language,
            'ocr_engine': ocr_engine,
            'translation_service': translation_service,
            'output_path': None,
            'error_message': None,
            'created_at': datetime.now().isoformat(),
            'completed_at': None
        }
        
        self.storage.save_job(job)
        temp_files = []  # Track temporary files for cleanup
        
        try:
            # Initialize OCR and Translator
            ocr = OCREngine(ocr_engine)
            translator = Translator(translation_service, api_key)
            
            self.update_progress(job_id, 10)
            
            # Convert PDF to images if needed
            images = []
            file_ext = Path(file_path).suffix.lower()
            
            if file_ext == '.pdf':
                self.update_progress(job_id, 15)
                images = convert_from_path(file_path)
            else:
                images = [Image.open(file_path)]
            
            self.update_progress(job_id, 25)
            
            # Perform OCR on all pages
            all_text_blocks = []
            for idx, img in enumerate(images):
                # Save temp image with unique name
                temp_path = Path(file_path).parent / f"temp_{job_id}_{idx}_{int(time.time())}.jpg"
                temp_files.append(temp_path)
                
                # Save and ensure file is written
                img.save(temp_path, 'JPEG')
                img.close()  # Close image to release file handle
                time.sleep(0.1)  # Give OS time to release file
                
                # Extract text
                text_blocks = await ocr.extract_text(str(temp_path))
                all_text_blocks.extend(text_blocks)
                
                progress = 25 + int((idx + 1) / len(images) * 45)
                self.update_progress(job_id, progress)
            
            # Detect language if not provided
            if not source_language and all_text_blocks:
                combined_text = ' '.join([b['text'] for b in all_text_blocks[:10]])
                source_language = await translator.detect_language(combined_text)
                job['source_language'] = source_language
                self.storage.save_job(job)
            
            self.update_progress(job_id, 75)
            
            # Create DOCX
            await self._create_docx(
                all_text_blocks,
                output_path,
                translator,
                source_language,
                target_language
            )
            
            self.update_progress(job_id, 95)
            
            # Mark as completed
            job['status'] = 'completed'
            job['progress'] = 100
            job['output_path'] = output_path
            job['completed_at'] = datetime.now().isoformat()
            self.storage.save_job(job)
            
            if self.progress_callback:
                self.progress_callback(job)
            
            return job
        
        except Exception as e:
            logger.error(f"Processing error: {e}")
            job['status'] = 'failed'
            job['error_message'] = str(e)
            self.storage.save_job(job)
            
            if self.progress_callback:
                self.progress_callback(job)
            
            raise e
        
        finally:
            # Clean up temporary files
            for temp_file in temp_files:
                self._safe_delete_file(temp_file)
    
    async def _create_docx1st(
        self,
        text_blocks: List[Dict],
        output_path: str,
        translator: Translator,
        source_lang: Optional[str],
        target_lang: Optional[str]
    ):
        """Create DOCX file from text blocks"""
        doc = Document()
        
        # Sort blocks by vertical position
#        sorted_blocks = sorted(text_blocks, key=lambda x: x['box'][0][1])

        # --- PATCH: safer sorting of OCR text blocks by vertical position ---

        def safe_sort_key(block):
            """
            Return a safe vertical sorting key for OCR blocks.
            If box is missing or malformed, return 0 to push it to the top.
            """
            try:
                box = block.get('box', [])
                if isinstance(box, list) and len(box) > 0 and isinstance(box[0], (list, tuple)) and len(box[0]) >= 2:
                    return box[0][1]
            except Exception:
                pass
            return 0

        # Filter out any invalid or empty boxes before sorting
        valid_text_blocks = [
            b for b in text_blocks
            if isinstance(b.get('box'), list)
            and len(b.get('box')) > 0
            and isinstance(b['box'][0], (list, tuple))
            and len(b['box'][0]) >= 2
        ]

        invalid_count = len(text_blocks) - len(valid_text_blocks)
        if invalid_count > 0:
            print(f"⚠️ Skipping {invalid_count} invalid OCR blocks with empty or malformed box data")

        print(f"📊 Total text_blocks: {len(text_blocks)}")
        for i, b in enumerate(text_blocks[:10]):  # limit output
            print(f"  [{i}] type={type(b.get('box'))}, box={b.get('box')}, text={b.get('text', '')[:50]!r}")

        sorted_blocks = sorted(valid_text_blocks, key=safe_sort_key)

        # --- continue with the rest of your docx generation logic below ---

        sorted_blocks = sorted(
            [b for b in text_blocks if isinstance(b.get('box'), list) and len(b.get('box')) > 0],
            key=safe_sort_key
        )
        
        
        
        # Group by lines
        lines = []
        current_line = []
        last_y = None
        threshold = 20
        
        for block in sorted_blocks:
            if not block['text'].strip():
                continue
            
            y = block['box'][0][1]
            
            if last_y is None or abs(y - last_y) < threshold:
                current_line.append(block)
            else:
                if current_line:
                    lines.append(sorted(current_line, key=lambda x: x['box'][0][0]))
                current_line = [block]
            
            last_y = y
        
        if current_line:
            lines.append(sorted(current_line, key=lambda x: x['box'][0][0]))
        
        # Create document with text
        for line in lines:
            line_text = ' '.join([block['text'] for block in line])
            
            # Translate if needed
            if translator.service != 'none' and target_lang and source_lang:
                line_text = await translator.translate(line_text, source_lang, target_lang)
            
            paragraph = doc.add_paragraph(line_text)
            paragraph.style.font.size = Pt(11)
        
        doc.save(output_path)


    async def _create_docx(
        self,
        text_blocks: List[Dict],
        output_path: str,
        translator,
        source_lang: Optional[str],
        target_lang: Optional[str]
    ):
        """Create DOCX file from OCR text blocks, with filtering, sorting, and translation support."""
        from docx import Document
        from docx.shared import Pt

        doc = Document()

        # --- STEP 1: Filter invalid blocks ---
        valid_text_blocks = []
        invalid_count = 0

        for b in text_blocks or []:
            if not isinstance(b, dict):
                invalid_count += 1
                continue

            box = b.get("box")
            text = b.get("text", "")

            # Check text
            if not text or not isinstance(text, str) or not text.strip():
                invalid_count += 1
                continue

            # Check box
            if not (
                isinstance(box, list)
                and len(box) == 4
                and all(
                    isinstance(p, (list, tuple))
                    and len(p) == 2
                    and isinstance(p[0], (int, float))
                    and isinstance(p[1], (int, float))
                    for p in box
                )
            ):
                invalid_count += 1
                continue

            valid_text_blocks.append(b)

        if invalid_count > 0:
            print(f"⚠️ Skipping {invalid_count} invalid OCR blocks with empty or malformed box data")

        # --- Debug preview of first 10 ---
        print(f"📊 Total text_blocks: {len(text_blocks)} / valid: {len(valid_text_blocks)}")
        for i, b in enumerate(valid_text_blocks[:10]):
            print(f"  [{i}] y_min={min(p[1] for p in b['box'])}, text={b['text']!r}")

        # --- STEP 2: Sort vertically ---
        def safe_sort_key(block):
            try:
                return min(p[1] for p in block['box'])
            except Exception:
                return 0

        sorted_blocks = sorted(valid_text_blocks, key=safe_sort_key)

        # --- STEP 3: Group into lines ---
        lines = []
        current_line = []
        last_y = None
        threshold = 20  # pixel distance to decide new line

        for block in sorted_blocks:
            y = block['box'][0][1]
            if last_y is None or abs(y - last_y) < threshold:
                current_line.append(block)
            else:
                if current_line:
                    # sort current line by X before adding
                    lines.append(sorted(current_line, key=lambda x: x['box'][0][0]))
                current_line = [block]
            last_y = y

        if current_line:
            lines.append(sorted(current_line, key=lambda x: x['box'][0][0]))

        # --- STEP 4: Write DOCX ---
        if not lines:
            # No text at all
            doc.add_paragraph("[No text recognized]")
        else:
            for line in lines:
                line_text = " ".join([b["text"] for b in line])

                # Translate if needed
                if translator.service != "none" and target_lang and source_lang:
                    line_text = await translator.translate(line_text, source_lang, target_lang)

                paragraph = doc.add_paragraph(line_text)
                paragraph.style.font.size = Pt(11)

        # --- STEP 5: Save ---
        doc.save(output_path)
        print(f"✅ DOCX created at: {output_path}")
