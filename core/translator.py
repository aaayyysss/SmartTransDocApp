import os
import logging
from typing import Optional
import asyncio

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Translator:
    """Handles text translation with different services"""
    
    def __init__(self, service='none', api_key: Optional[str] = None):
        self.service = service
        self.api_key = api_key or os.environ.get('EMERGENT_LLM_KEY')
    
    async def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """Translate text"""
        if self.service == 'none' or not target_lang:
            return text
        
        if self.service == 'openai':
            return await self._translate_openai(text, source_lang, target_lang)
        elif self.service == 'deepl':
            return await self._translate_deepl(text, target_lang)
        elif self.service == 'marianmt':
            return await self._translate_marianmt(text, source_lang, target_lang)
        else:
            return text
    
    async def _translate_openai(self, text: str, source_lang: str, target_lang: str) -> str:
        """Translate using OpenAI"""
        try:
            from emergentintegrations.llm.chat import LlmChat, UserMessage
            import uuid
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=str(uuid.uuid4()),
                system_message=f"You are a professional translator. Translate the following text from {source_lang} to {target_lang}. Only return the translated text, nothing else."
            ).with_model("openai", "gpt-4o-mini")
            
            user_message = UserMessage(text=text)
            response = await chat.send_message(user_message)
            return response
        
        except Exception as e:
            logger.error(f"OpenAI translation error: {e}")
            return text
    
    async def _translate_deepl(self, text: str, target_lang: str) -> str:
        """Translate using DeepL"""
        try:
            import deepl
            
            def _run():
                translator = deepl.Translator(self.api_key)
                result = translator.translate_text(text, target_lang=target_lang.upper())
                return result.text
            
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, _run)
        
        except Exception as e:
            logger.error(f"DeepL translation error: {e}")
            return text
    
    async def _translate_marianmt(self, text: str, source_lang: str, target_lang: str) -> str:
        """Translate using MarianMT"""
        try:
            from transformers import MarianMTModel, MarianTokenizer
            
            def _run():
                model_name = f'Helsinki-NLP/opus-mt-{source_lang}-{target_lang}'
                tokenizer = MarianTokenizer.from_pretrained(model_name)
                model = MarianMTModel.from_pretrained(model_name)
                
                translated = model.generate(**tokenizer(text, return_tensors="pt", padding=True))
                return tokenizer.decode(translated[0], skip_special_tokens=True)
            
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, _run)
        
        except Exception as e:
            logger.error(f"MarianMT translation error: {e}")
            return text
    
    async def detect_language(self, text: str) -> str:
        """Detect language of text"""
        try:
            from langdetect import detect
            return detect(text)
        except:
            return "unknown"
