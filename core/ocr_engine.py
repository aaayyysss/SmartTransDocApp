import asyncio
from pathlib import Path
from typing import List, Dict, Optional
from PIL import Image
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OCREngine:
    """Handles OCR processing with different engines"""
    
    def __init__(self, engine='tesseract'):
        self.engine = engine
        self._check_availability()
    
    def _check_availability(self):
        """Check if OCR engine is available"""
        if self.engine == 'tesseract':
            try:
                import pytesseract
                pytesseract.get_tesseract_version()
                logger.info("Tesseract OCR is available")
            except Exception as e:
                logger.error(f"Tesseract not found: {e}")
                logger.error("Please install Tesseract OCR:")
                logger.error("  Windows: https://github.com/UB-Mannheim/tesseract/wiki")
                logger.error("  Linux: sudo apt-get install tesseract-ocr")
                logger.error("  macOS: brew install tesseract")
                raise RuntimeError("Tesseract OCR is not installed or not in PATH. Please install it first.")
        
        elif self.engine == 'paddleocr':
            try:
                import paddleocr
                logger.info("PaddleOCR is available")
            except Exception as e:
                logger.error(f"PaddleOCR not found: {e}")
                raise RuntimeError("PaddleOCR is not installed. Run: pip install paddleocr paddlepaddle")
    
    async def extract_text(self, image_path: str) -> List[Dict]:
        """Extract text from image"""
        # Validate image file exists and is readable
        if not Path(image_path).exists():
            raise RuntimeError(f"Image file not found: {image_path}")
        
        try:
            # Try to open image to verify it's valid
            test_img = Image.open(image_path)
            test_img.close()
        except Exception as e:
            raise RuntimeError(f"Invalid or corrupted image file: {e}")
        
        if self.engine == 'paddleocr':
            return await self._paddleocr_extract(image_path)
        elif self.engine == 'tesseract':
            return await self._tesseract_extract(image_path)
        else:
            raise ValueError(f"Unknown OCR engine: {self.engine}")
    
    async def _paddleocr_extract(self, image_path: str) -> List[Dict]:
        """Extract text using PaddleOCR"""
        try:
            from paddleocr import PaddleOCR
            
            def _run():
                logger.info(f"Starting PaddleOCR extraction for: {image_path}")
                ocr = PaddleOCR(use_angle_cls=True, lang='en')
                result = ocr.ocr(str(image_path))
                
                logger.info(f"PaddleOCR raw result type: {type(result)}")
                logger.info(f"PaddleOCR result length: {len(result) if result else 0}")
                
                text_blocks = []
                if result and len(result) > 0 and result[0]:
                    logger.info(f"Processing {len(result[0])} OCR lines")
                    for idx, line in enumerate(result[0]):
                        try:
                            # PaddleOCR returns: [[box_coords], (text, confidence)]
                            if len(line) < 2:
                                logger.warning(f"Line {idx} has invalid format (length < 2)")
                                continue
                            
                            box = line[0]
                            text_info = line[1]
                            
                            logger.debug(f"Line {idx}: text_info type = {type(text_info)}, value = {text_info}")
                            
                            # text_info can be tuple (text, confidence) or just text
                            if isinstance(text_info, (tuple, list)) and len(text_info) >= 2:
                                text = str(text_info[0])
                                confidence = float(text_info[1])
                            elif isinstance(text_info, str):
                                text = text_info
                                confidence = 1.0
                            else:
                                text = str(text_info)
                                confidence = 1.0
                            
                            if text.strip():  # Only add non-empty text
                                text_blocks.append({
                                    'text': text,
                                    'box': box,
                                    'confidence': confidence
                                })
                                logger.debug(f"Added text block: '{text[:50]}...'")
                        except Exception as e:
                            logger.warning(f"Skipping line {idx} due to error: {e}")
                            continue
                
                logger.info(f"Extracted {len(text_blocks)} text blocks successfully")
                return text_blocks
            
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, _run)
        
        except Exception as e:
            logger.error(f"PaddleOCR error: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            raise RuntimeError(f"PaddleOCR failed: {e}. Try using Tesseract instead or check if the image is valid.")
    
    async def _tesseract_extract(self, image_path: str) -> List[Dict]:
        """Extract text using Tesseract"""
        try:
            import pytesseract
            from PIL import Image
            
            def _run():
                img = Image.open(image_path)
                data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
                
                text_blocks = []
                n_boxes = len(data['text'])
                for i in range(n_boxes):
                    if int(data['conf'][i]) > 0 and data['text'][i].strip():
                        x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                        text = data['text'][i]
                        text_blocks.append({
                            'text': text,
                            'box': [[x, y], [x+w, y], [x+w, y+h], [x, y+h]],
                            'confidence': data['conf'][i] / 100
                        })
                return text_blocks
            
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, _run)
        
        except Exception as e:
            logger.error(f"Tesseract error: {e}")
            raise RuntimeError(f"Tesseract OCR failed: {e}. Make sure Tesseract is installed and in your PATH.")
