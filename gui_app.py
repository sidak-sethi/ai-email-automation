#!/usr/bin/env python3
"""
GUI Application for Email Automation
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
import sys
from datetime import datetime
from main import EmailAutomationApp

class EmailAutomationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Email Automation Application")
        self.root.geometry("800x600")
        
        # Variables
        self.excel_file = tk.StringVar()
        self.email_column = tk.StringVar()
        self.company_column = tk.StringVar()
        self.name_column = tk.StringVar()
        self.sender_name = tk.StringVar(value="Your Name")
        self.dry_run = tk.BooleanVar(value=True)
        
        # Create GUI
        self.create_widgets()
        
    def create_widgets(self):
        """Create GUI widgets"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Email Automation Application", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # File selection
        ttk.Label(main_frame, text="Excel File:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.excel_file, width=50).grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        ttk.Button(main_frame, text="Browse", command=self.browse_file).grid(row=1, column=2, padx=(5, 0), pady=5)
        
        # Column configuration
        ttk.Label(main_frame, text="Email Column:").grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.email_column, width=30).grid(row=2, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(main_frame, text="Company Column:").grid(row=3, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.company_column, width=30).grid(row=3, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(main_frame, text="Name Column (Optional):").grid(row=4, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.name_column, width=30).grid(row=4, column=1, sticky=tk.W, pady=5)
        
        # Sender configuration
        ttk.Label(main_frame, text="Sender Name:").grid(row=5, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.sender_name, width=30).grid(row=5, column=1, sticky=tk.W, pady=5)
        
        # Options
        ttk.Checkbutton(main_frame, text="Dry Run (Preview emails without sending)", 
                       variable=self.dry_run).grid(row=6, column=0, columnspan=2, sticky=tk.W, pady=10)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=7, column=0, columnspan=3, pady=20)
        
        ttk.Button(button_frame, text="Test Setup", command=self.test_setup).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Start Automation", command=self.start_automation).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear Log", command=self.clear_log).pack(side=tk.LEFT, padx=5)
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Log area
        ttk.Label(main_frame, text="Log Output:").grid(row=9, column=0, sticky=tk.W, pady=(20, 5))
        
        self.log_text = scrolledtext.ScrolledText(main_frame, height=15, width=80)
        self.log_text.grid(row=10, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Configure row weight for log area
        main_frame.rowconfigure(10, weight=1)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=11, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
    def browse_file(self):
        """Browse for Excel file"""
        filename = filedialog.askopenfilename(
            title="Select Excel File",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")]
        )
        if filename:
            self.excel_file.set(filename)
            self.log_message(f"Selected file: {filename}")
    
    def log_message(self, message):
        """Add message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def clear_log(self):
        """Clear log output"""
        self.log_text.delete(1.0, tk.END)
    
    def test_setup(self):
        """Test the setup"""
        def run_test():
            self.status_var.set("Testing setup...")
            self.progress.start()
            
            try:
                # Import and run test
                from test_setup import main as test_main
                
                # Redirect stdout to capture test output
                import io
                import sys
                
                old_stdout = sys.stdout
                sys.stdout = io.StringIO()
                
                success = test_main()
                
                output = sys.stdout.getvalue()
                sys.stdout = old_stdout
                
                # Display results
                self.log_message("=== Setup Test Results ===")
                for line in output.split('\n'):
                    if line.strip():
                        self.log_message(line)
                
                if success:
                    self.log_message("✅ Setup test completed successfully!")
                else:
                    self.log_message("❌ Setup test failed. Please check the issues above.")
                
            except Exception as e:
                self.log_message(f"❌ Error running setup test: {e}")
            
            finally:
                self.progress.stop()
                self.status_var.set("Ready")
        
        threading.Thread(target=run_test, daemon=True).start()
    
    def start_automation(self):
        """Start the email automation process"""
        if not self.excel_file.get():
            messagebox.showerror("Error", "Please select an Excel file")
            return
        
        if not os.path.exists(self.excel_file.get()):
            messagebox.showerror("Error", "Selected file does not exist")
            return
        
        def run_automation():
            self.status_var.set("Running automation...")
            self.progress.start()
            
            try:
                # Create custom stdout to capture output
                import io
                import sys
                
                class LogCapture:
                    def __init__(self, gui):
                        self.gui = gui
                        self.buffer = ""
                    
                    def write(self, text):
                        self.buffer += text
                        if '\n' in text:
                            lines = self.buffer.split('\n')
                            self.buffer = lines[-1]
                            for line in lines[:-1]:
                                if line.strip():
                                    self.gui.log_message(line)
                    
                    def flush(self):
                        if self.buffer.strip():
                            self.gui.log_message(self.buffer)
                            self.buffer = ""
                
                # Redirect stdout
                old_stdout = sys.stdout
                log_capture = LogCapture(self)
                sys.stdout = log_capture
                
                # Create and run automation
                app = EmailAutomationApp()
                app.run_full_automation(
                    excel_file=self.excel_file.get(),
                    email_column=self.email_column.get() or None,
                    company_column=self.company_column.get() or None,
                    name_column=self.name_column.get() or None,
                    sender_name=self.sender_name.get(),
                    dry_run=self.dry_run.get()
                )
                
                # Restore stdout
                sys.stdout = old_stdout
                log_capture.flush()
                
                self.log_message("🎉 Automation completed!")
                
            except Exception as e:
                self.log_message(f"❌ Error during automation: {e}")
                import traceback
                self.log_message(traceback.format_exc())
            
            finally:
                self.progress.stop()
                self.status_var.set("Ready")
        
        threading.Thread(target=run_automation, daemon=True).start()

def main():
    """Main function"""
    root = tk.Tk()
    app = EmailAutomationGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main() 