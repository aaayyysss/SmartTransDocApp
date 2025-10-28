import customtkinter as ctk
from tkinter import messagebox
import os

class ProcessDialog(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("Processing Document")
        self.geometry("500x400")
        
        # Center dialog
        self.center_dialog(parent)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
        
    def center_dialog(self, parent):
        """Center dialog on parent window"""
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (500 // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (400 // 2)
        self.geometry(f'500x400+{x}+{y}')
    
    def create_widgets(self):
        """Create processing widgets"""
        # Main frame
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        self.title_label = ctk.CTkLabel(
            main_frame,
            text="🔄 Processing Document",
            font=("Arial", 24, "bold")
        )
        self.title_label.pack(pady=(20, 30))
        
        # Status label
        self.status_label = ctk.CTkLabel(
            main_frame,
            text="Initializing...",
            font=("Arial", 14),
            text_color="gray"
        )
        self.status_label.pack(pady=10)
        
        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(
            main_frame,
            width=400,
            height=20
        )
        self.progress_bar.pack(pady=20)
        self.progress_bar.set(0)
        
        # Progress percentage
        self.progress_label = ctk.CTkLabel(
            main_frame,
            text="0%",
            font=("Arial", 18, "bold")
        )
        self.progress_label.pack(pady=10)
        
        # Steps frame
        self.steps_frame = ctk.CTkFrame(main_frame)
        self.steps_frame.pack(fill="x", pady=20, padx=20)
        
        self.steps = [
            "⌛ File Upload",
            "⌛ OCR Processing",
            "⌛ Translation",
            "⌛ Document Generation"
        ]
        
        self.step_labels = []
        for step in self.steps:
            label = ctk.CTkLabel(
                self.steps_frame,
                text=step,
                font=("Arial", 11),
                anchor="w"
            )
            label.pack(fill="x", pady=5)
            self.step_labels.append(label)
    
    def update_progress(self, job):
        """Update progress display"""
        progress = job['progress']
        status = job['status']
        
        # Update progress bar
        self.progress_bar.set(progress / 100)
        self.progress_label.configure(text=f"{progress}%")
        
        # Update status
        if status == 'processing':
            if progress >= 75:
                self.status_label.configure(text="Generating document...")
            elif progress >= 25:
                self.status_label.configure(text="Extracting text...")
            else:
                self.status_label.configure(text="Loading document...")
        
        # Update steps
        if progress >= 10:
            self.step_labels[0].configure(text="✅ File Upload")
        if progress >= 30:
            self.step_labels[1].configure(text="✅ OCR Processing")
        if progress >= 75:
            self.step_labels[2].configure(text="✅ Translation")
        if progress >= 95:
            self.step_labels[3].configure(text="✅ Document Generation")
        
        self.update()
    
    def show_completion(self, job):
        """Show completion message"""
        self.title_label.configure(text="✅ Processing Complete!")
        self.status_label.configure(
            text=f"Document saved successfully!",
            text_color="green"
        )
        self.progress_bar.set(1)
        self.progress_label.configure(text="100%")
        
        # Update all steps
        for i, label in enumerate(self.step_labels):
            label.configure(text=self.steps[i].replace("⌛", "✅"))
        
        # Add close button
        close_btn = ctk.CTkButton(
            self.steps_frame,
            text="Close",
            command=self.close_success,
            font=("Arial", 14, "bold"),
            height=40,
            width=200
        )
        close_btn.pack(pady=20)
        
        # Show output location
        if job.get('output_path'):
            output_frame = ctk.CTkFrame(self.steps_frame, fg_color=("#E8F4F8", "#1F2937"))
            output_frame.pack(fill="x", pady=10)
            
            output_label = ctk.CTkLabel(
                output_frame,
                text=f"📂 Saved to:\n{job['output_path']}",
                font=("Arial", 10),
                justify="left"
            )
            output_label.pack(padx=10, pady=10)
            
            # Open folder button
            open_btn = ctk.CTkButton(
                output_frame,
                text="Open Folder",
                command=lambda: self.open_folder(job['output_path']),
                height=30,
                width=150
            )
            open_btn.pack(pady=(0, 10))
    
    def show_error(self, error_message):
        """Show error message"""
        self.title_label.configure(text="❌ Processing Failed")
        self.status_label.configure(
            text=f"Error: {error_message}",
            text_color="red"
        )
        
        # Add close button
        close_btn = ctk.CTkButton(
            self.steps_frame,
            text="Close",
            command=self.destroy,
            font=("Arial", 14),
            height=40,
            width=200,
            fg_color="red"
        )
        close_btn.pack(pady=20)
    
    def close_success(self):
        """Close dialog after success"""
        messagebox.showinfo(
            "Success",
            "Document processed successfully!\nYou can view it in the Documents section."
        )
        self.destroy()
    
    def open_folder(self, file_path):
        """Open folder containing the file"""
        import os
        import platform
        import subprocess
        
        folder = os.path.dirname(file_path)
        
        if platform.system() == 'Windows':
            os.startfile(folder)
        elif platform.system() == 'Darwin':  # macOS
            subprocess.Popen(['open', folder])
        else:  # Linux
            subprocess.Popen(['xdg-open', folder])
