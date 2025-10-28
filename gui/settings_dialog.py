import customtkinter as ctk
from tkinter import messagebox

class SettingsDialog(ctk.CTkToplevel):
    def __init__(self, parent, storage):
        super().__init__(parent)
        
        self.storage = storage
        self.config = storage.get_config()
        
        self.title("Settings")
        self.geometry("600x550")
        
        # Center dialog
        self.center_dialog(parent)
        
        self.create_widgets()
        
    def center_dialog(self, parent):
        """Center dialog on parent window"""
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (600 // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (550 // 2)
        self.geometry(f'600x550+{x}+{y}')
    
    def _check_tesseract(self):
        """Check if Tesseract is available"""
        try:
            import pytesseract
            pytesseract.get_tesseract_version()
            return True
        except:
            return False
    
    def _check_paddleocr(self):
        """Check if PaddleOCR is available"""
        try:
            import paddleocr
            return True
        except:
            return False
    
    def create_widgets(self):
        """Create settings widgets"""
        # Main frame
        main_frame = ctk.CTkScrollableFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title = ctk.CTkLabel(
            main_frame,
            text="⚙️ Settings",
            font=("Arial", 24, "bold")
        )
        title.pack(pady=(0, 20))
        
        # OCR Engine
        ocr_label = ctk.CTkLabel(
            main_frame,
            text="OCR Engine",
            font=("Arial", 16, "bold"),
            anchor="w"
        )
        ocr_label.pack(fill="x", pady=(10, 5))
        
        # Check which engines are available
        tesseract_available = self._check_tesseract()
        paddleocr_available = self._check_paddleocr()
        
        ocr_desc_text = "Select the OCR engine for text extraction\n"
        if not tesseract_available:
            ocr_desc_text += "⚠️ Tesseract not found - install it or use PaddleOCR\n"
        if paddleocr_available:
            ocr_desc_text += "✅ PaddleOCR is available"
        
        ocr_desc = ctk.CTkLabel(
            main_frame,
            text=ocr_desc_text,
            font=("Arial", 11),
            text_color="gray" if tesseract_available else "orange",
            anchor="w",
            justify="left"
        )
        ocr_desc.pack(fill="x", pady=(0, 10))
        
        self.ocr_var = ctk.StringVar(value=self.config.get('ocr_engine', 'tesseract'))
        ocr_menu = ctk.CTkOptionMenu(
            main_frame,
            variable=self.ocr_var,
            values=["tesseract", "paddleocr"],
            width=300
        )
        ocr_menu.pack(fill="x", pady=(0, 20))
        
        # Translation Service
        trans_label = ctk.CTkLabel(
            main_frame,
            text="Translation Service",
            font=("Arial", 16, "bold"),
            anchor="w"
        )
        trans_label.pack(fill="x", pady=(10, 5))
        
        trans_desc = ctk.CTkLabel(
            main_frame,
            text="Choose translation service (select 'none' to skip translation)",
            font=("Arial", 11),
            text_color="gray",
            anchor="w"
        )
        trans_desc.pack(fill="x", pady=(0, 10))
        
        self.trans_var = ctk.StringVar(value=self.config.get('translation_service', 'none'))
        trans_menu = ctk.CTkOptionMenu(
            main_frame,
            variable=self.trans_var,
            values=["none", "openai", "deepl", "marianmt"],
            command=self.on_translation_change,
            width=300
        )
        trans_menu.pack(fill="x", pady=(0, 20))
        
        # API Keys Frame
        self.api_frame = ctk.CTkFrame(main_frame)
        self.api_frame.pack(fill="x", pady=(10, 20))
        
        # OpenAI API Key
        self.openai_label = ctk.CTkLabel(
            self.api_frame,
            text="OpenAI API Key (Optional - Uses Emergent LLM key if empty)",
            font=("Arial", 12, "bold"),
            anchor="w"
        )
        
        self.openai_entry = ctk.CTkEntry(
            self.api_frame,
            placeholder_text="sk-...",
            show="•",
            width=400
        )
        if self.config.get('openai_api_key'):
            self.openai_entry.insert(0, self.config.get('openai_api_key'))
        
        # DeepL API Key
        self.deepl_label = ctk.CTkLabel(
            self.api_frame,
            text="DeepL API Key (Required for DeepL)",
            font=("Arial", 12, "bold"),
            anchor="w"
        )
        
        self.deepl_entry = ctk.CTkEntry(
            self.api_frame,
            placeholder_text="Your DeepL API key",
            show="•",
            width=400
        )
        if self.config.get('deepl_api_key'):
            self.deepl_entry.insert(0, self.config.get('deepl_api_key'))
        
        # Update visibility based on selection
        self.on_translation_change(self.trans_var.get())
        
        # Info text
        info_frame = ctk.CTkFrame(main_frame, fg_color=("#E8F4F8", "#1F2937"))
        info_frame.pack(fill="x", pady=20)
        
        info_text = ctk.CTkLabel(
            info_frame,
            text="💡 About Emergent LLM Key\n\n"
                 "The Emergent LLM key is a universal key that works with OpenAI, Claude, and Gemini.\n"
                 "When you use it, credits are deducted from your key balance.\n"
                 "You can always replace it with your own API keys.",
            font=("Arial", 10),
            justify="left"
        )
        info_text.pack(padx=15, pady=15)
        
        # Buttons
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=20)
        
        save_btn = ctk.CTkButton(
            button_frame,
            text="Save Settings",
            command=self.save_settings,
            font=("Arial", 14, "bold"),
            height=40,
            width=200
        )
        save_btn.pack(side="left", padx=5)
        
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=self.destroy,
            font=("Arial", 14),
            height=40,
            width=150,
            fg_color="gray"
        )
        cancel_btn.pack(side="left", padx=5)
    
    def on_translation_change(self, selection):
        """Show/hide API key fields based on translation service"""
        # Clear API frame
        for widget in self.api_frame.winfo_children():
            widget.pack_forget()
        
        if selection == "openai":
            self.openai_label.pack(fill="x", pady=(10, 5))
            self.openai_entry.pack(fill="x", pady=(0, 10))
        elif selection == "deepl":
            self.deepl_label.pack(fill="x", pady=(10, 5))
            self.deepl_entry.pack(fill="x", pady=(0, 10))
    
    def save_settings(self):
        """Save settings"""
        config = {
            'ocr_engine': self.ocr_var.get(),
            'translation_service': self.trans_var.get(),
            'openai_api_key': self.openai_entry.get() if self.trans_var.get() == 'openai' else '',
            'deepl_api_key': self.deepl_entry.get() if self.trans_var.get() == 'deepl' else ''
        }
        
        self.storage.save_config(config)
        messagebox.showinfo("Success", "Settings saved successfully!")
        self.destroy()
