import customtkinter as ctk
from tkinter import messagebox
import os
from pathlib import Path

class DocumentsDialog(ctk.CTkToplevel):
    def __init__(self, parent, storage):
        super().__init__(parent)
        
        self.storage = storage
        
        self.title("Processed Documents")
        self.geometry("800x600")
        
        # Center dialog
        self.center_dialog(parent)
        
        self.create_widgets()
        self.load_documents()
        
    def center_dialog(self, parent):
        """Center dialog on parent window"""
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (800 // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (600 // 2)
        self.geometry(f'800x600+{x}+{y}')
    
    def create_widgets(self):
        """Create widgets"""
        # Title frame
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        title = ctk.CTkLabel(
            title_frame,
            text="📂 Processed Documents",
            font=("Arial", 24, "bold")
        )
        title.pack(side="left")
        
        refresh_btn = ctk.CTkButton(
            title_frame,
            text="🔄 Refresh",
            command=self.load_documents,
            width=100,
            height=30
        )
        refresh_btn.pack(side="right")
        
        # Scrollable frame for documents
        self.docs_frame = ctk.CTkScrollableFrame(self)
        self.docs_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))
    
    def load_documents(self):
        """Load and display documents"""
        # Clear existing
        for widget in self.docs_frame.winfo_children():
            widget.destroy()
        
        # Get all jobs
        jobs = self.storage.get_all_jobs()
        
        if not jobs:
            no_docs_label = ctk.CTkLabel(
                self.docs_frame,
                text="No documents processed yet.\nProcess your first document to see it here!",
                font=("Arial", 14),
                text_color="gray"
            )
            no_docs_label.pack(pady=50)
            return
        
        # Display each job
        for job in jobs:
            self.create_job_card(job)
    
    def create_job_card(self, job):
        """Create a card for a job"""
        card = ctk.CTkFrame(self.docs_frame)
        card.pack(fill="x", pady=10, padx=5)
        
        # Left side - icon and info
        left_frame = ctk.CTkFrame(card, fg_color="transparent")
        left_frame.pack(side="left", fill="both", expand=True, padx=15, pady=15)
        
        # Status icon
        status = job['status']
        if status == 'completed':
            icon = "✅"
            color = "green"
        elif status == 'failed':
            icon = "❌"
            color = "red"
        elif status == 'processing':
            icon = "🔄"
            color = "orange"
        else:
            icon = "⌛"
            color = "gray"
        
        # Info frame
        info_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        info_frame.pack(fill="x")
        
        # Filename
        filename_label = ctk.CTkLabel(
            info_frame,
            text=f"{icon} {job['filename']}",
            font=("Arial", 14, "bold"),
            anchor="w"
        )
        filename_label.pack(side="left")
        
        # Details
        details_text = f"Status: {status.title()} • OCR: {job['ocr_engine']} • Translation: {job['translation_service']}"
        if job.get('source_language'):
            details_text += f" • Language: {job['source_language']}"
        
        details_label = ctk.CTkLabel(
            left_frame,
            text=details_text,
            font=("Arial", 10),
            text_color="gray",
            anchor="w"
        )
        details_label.pack(fill="x", pady=(5, 0))
        
        # Date
        date_label = ctk.CTkLabel(
            left_frame,
            text=f"Created: {job['created_at'][:19]}",
            font=("Arial", 9),
            text_color="gray",
            anchor="w"
        )
        date_label.pack(fill="x", pady=(5, 0))
        
        # Right side - buttons
        if status == 'completed' and job.get('output_path'):
            right_frame = ctk.CTkFrame(card, fg_color="transparent")
            right_frame.pack(side="right", padx=15)
            
            open_btn = ctk.CTkButton(
                right_frame,
                text="Open File",
                command=lambda: self.open_file(job['output_path']),
                width=100,
                height=35
            )
            open_btn.pack(pady=5)
            
            folder_btn = ctk.CTkButton(
                right_frame,
                text="Open Folder",
                command=lambda: self.open_folder(job['output_path']),
                width=100,
                height=35,
                fg_color="gray"
            )
            folder_btn.pack(pady=5)
        
        elif status == 'failed' and job.get('error_message'):
            error_frame = ctk.CTkFrame(card, fg_color=("#FEE2E2", "#7F1D1D"))
            error_frame.pack(fill="x", padx=15, pady=(0, 10))
            
            error_label = ctk.CTkLabel(
                error_frame,
                text=f"Error: {job['error_message']}",
                font=("Arial", 10),
                text_color="#DC2626",
                anchor="w"
            )
            error_label.pack(padx=10, pady=5)
    
    def open_file(self, file_path):
        """Open the processed file"""
        import platform
        import subprocess
        
        if not os.path.exists(file_path):
            messagebox.showerror("Error", "File not found!")
            return
        
        try:
            if platform.system() == 'Windows':
                os.startfile(file_path)
            elif platform.system() == 'Darwin':  # macOS
                subprocess.Popen(['open', file_path])
            else:  # Linux
                subprocess.Popen(['xdg-open', file_path])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open file: {str(e)}")
    
    def open_folder(self, file_path):
        """Open folder containing the file"""
        import platform
        import subprocess
        
        folder = os.path.dirname(file_path)
        
        try:
            if platform.system() == 'Windows':
                os.startfile(folder)
            elif platform.system() == 'Darwin':  # macOS
                subprocess.Popen(['open', folder])
            else:  # Linux
                subprocess.Popen(['xdg-open', folder])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open folder: {str(e)}")
