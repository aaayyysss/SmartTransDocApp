import customtkinter as ctk
from tkinter import filedialog, messagebox
import asyncio
import sys
from pathlib import Path
import threading
import traceback

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.storage import Storage
from core.document_processor import DocumentProcessor
from gui.settings_dialog import SettingsDialog
from gui.process_dialog import ProcessDialog
from gui.documents_dialog import DocumentsDialog

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class SmartTransDocApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Initialize storage
        self.storage = Storage(use_sqlite=False)
        self.processor = None
        
        # Configure window
        self.title("SmartTransDoc - Multilingual OCR & Translation")
        self.geometry("900x700")
        
        # Center window
        self.center_window()
        
        # Create UI
        self.create_widgets()
        
    def center_window(self):
        """Center window on screen"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """Create main UI widgets"""
        # Header frame
        header_frame = ctk.CTkFrame(self, fg_color=("#E8F4F8", "#1F2937"))
        header_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        # Title
        title = ctk.CTkLabel(
            header_frame,
            text="SmartTransDoc",
            font=("Arial", 32, "bold"),
            text_color=("#1E40AF", "#60A5FA")
        )
        title.pack(pady=20)
        
        subtitle = ctk.CTkLabel(
            header_frame,
            text="Multilingual OCR & Translation - Desktop Edition",
            font=("Arial", 14),
            text_color=("#6B7280", "#9CA3AF")
        )
        subtitle.pack(pady=(0, 20))
        
        # Main content frame
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Upload section
        upload_frame = ctk.CTkFrame(content_frame)
        upload_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        upload_label = ctk.CTkLabel(
            upload_frame,
            text="📄 Upload Document",
            font=("Arial", 20, "bold")
        )
        upload_label.pack(pady=(30, 20))
        
        upload_desc = ctk.CTkLabel(
            upload_frame,
            text="Select a PDF or image file (JPG, PNG) to process",
            font=("Arial", 12),
            text_color="gray"
        )
        upload_desc.pack(pady=(0, 30))
        
        # File path display
        self.file_path_var = ctk.StringVar(value="No file selected")
        file_path_label = ctk.CTkLabel(
            upload_frame,
            textvariable=self.file_path_var,
            font=("Arial", 11),
            text_color="#6B7280"
        )
        file_path_label.pack(pady=10)
        
        # Upload button
        upload_btn = ctk.CTkButton(
            upload_frame,
            text="Browse Files",
            command=self.browse_file,
            font=("Arial", 14, "bold"),
            height=45,
            width=200,
            corner_radius=25
        )
        upload_btn.pack(pady=20)
        
        # Process button
        self.process_btn = ctk.CTkButton(
            upload_frame,
            text="Process Document",
            command=self.process_document,
            font=("Arial", 16, "bold"),
            height=50,
            width=250,
            corner_radius=25,
            state="disabled"
        )
        self.process_btn.pack(pady=10)
        
        # Bottom buttons frame
        buttons_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=10)
        
        # Documents button
        docs_btn = ctk.CTkButton(
            buttons_frame,
            text="📂 View Documents",
            command=self.open_documents,
            font=("Arial", 13),
            height=40,
            width=180
        )
        docs_btn.pack(side="left", padx=5)
        
        # Settings button
        settings_btn = ctk.CTkButton(
            buttons_frame,
            text="⚙️ Settings",
            command=self.open_settings,
            font=("Arial", 13),
            height=40,
            width=180
        )
        settings_btn.pack(side="left", padx=5)
        
        # Features section
        features_frame = ctk.CTkFrame(content_frame)
        features_frame.pack(fill="x", pady=10)
        
        features_label = ctk.CTkLabel(
            features_frame,
            text="✨ Features",
            font=("Arial", 16, "bold")
        )
        features_label.pack(pady=15)
        
        features_text = ctk.CTkLabel(
            features_frame,
            text="• Multiple OCR engines (PaddleOCR, Tesseract)\n"
                 "• Translation services (OpenAI, DeepL, MarianMT)\n"
                 "• Layout-preserved DOCX output\n"
                 "• Automatic language detection",
            font=("Arial", 11),
            justify="left"
        )
        features_text.pack(pady=(0, 15))
        
        self.selected_file = None
    
    def browse_file(self):
        """Browse and select file"""
        file_path = filedialog.askopenfilename(
            title="Select Document",
            filetypes=[
                ("All Supported", "*.pdf *.jpg *.jpeg *.png"),
                ("PDF files", "*.pdf"),
                ("Image files", "*.jpg *.jpeg *.png"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.selected_file = file_path
            self.file_path_var.set(Path(file_path).name)
            self.process_btn.configure(state="normal")
    
    def process_document(self):
        """Process selected document"""
        if not self.selected_file:
            messagebox.showwarning("No File", "Please select a file first.")
            return
        
        # Ask for output location
        output_path = filedialog.asksaveasfilename(
            title="Save Processed Document",
            defaultextension=".docx",
            filetypes=[("Word Document", "*.docx")],
            initialfile=Path(self.selected_file).stem + "_processed.docx"
        )
        
        if not output_path:
            return
        
        # Get config
        config = self.storage.get_config()
        
        # Check if OCR engine is available
        try:
            from core.ocr_engine import OCREngine
            test_ocr = OCREngine(config.get('ocr_engine', 'tesseract'))
        except RuntimeError as e:
            messagebox.showerror(
                "OCR Engine Error",
                str(e) + "\n\nPlease install Tesseract OCR and try again."
            )
            return
        
        # Open process dialog
        dialog = ProcessDialog(self)
        
        # Process in thread
        def run_processing():
            error_message = None
            try:
                # Create new event loop for this thread
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                processor = DocumentProcessor(
                    self.storage,
                    progress_callback=lambda job: self.after(0, lambda j=job: dialog.update_progress(j))
                )
                
                api_key = None
                if config.get('translation_service') == 'openai':
                    api_key = config.get('openai_api_key') or None
                elif config.get('translation_service') == 'deepl':
                    api_key = config.get('deepl_api_key')
                
                result = loop.run_until_complete(
                    processor.process_document(
                        self.selected_file,
                        output_path,
                        ocr_engine=config.get('ocr_engine', 'tesseract'),
                        translation_service=config.get('translation_service', 'none'),
                        api_key=api_key
                    )
                )
                
                loop.close()
                
                # Show completion
                self.after(0, lambda: dialog.show_completion(result))
                
            except Exception as e:
                error_message = str(e)
                traceback.print_exc()
                # Show error using captured message
                self.after(0, lambda msg=error_message: dialog.show_error(msg))
        
        thread = threading.Thread(target=run_processing, daemon=True)
        thread.start()
    
    def open_settings(self):
        """Open settings dialog"""
        dialog = SettingsDialog(self, self.storage)
        dialog.grab_set()
    
    def open_documents(self):
        """Open documents history dialog"""
        dialog = DocumentsDialog(self, self.storage)
        dialog.grab_set()

def main():
    app = SmartTransDocApp()
    app.mainloop()

if __name__ == "__main__":
    main()
