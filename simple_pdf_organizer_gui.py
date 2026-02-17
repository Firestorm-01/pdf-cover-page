#!/usr/bin/env python3
"""
Simple PDF Cover Page Adder - GUI

Easy interface to add professional cover pages to PDFs.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
from pathlib import Path

from simple_pdf_organizer import SimplePDFOrganizer


class AutocompleteEntry(ttk.Entry):
    """Entry widget with autocomplete"""
    
    def __init__(self, master, completevalues=None, **kwargs):
        super().__init__(master, **kwargs)
        self.completevalues = completevalues or []
        self.listbox = None
        self.listbox_frame = None
        self.bind('<KeyRelease>', self.on_keyrelease)
        self.bind('<FocusOut>', self.on_focus_out)
    
    def update_completevalues(self, values):
        self.completevalues = values
    
    def on_keyrelease(self, event):
        if event.keysym in ('Up', 'Down', 'Return', 'Escape'):
            return
        
        value = self.get()
        if value == '':
            self.close_listbox()
        else:
            matches = [item for item in self.completevalues 
                      if item.lower().startswith(value.lower())]
            if matches:
                self.show_listbox(matches)
            else:
                self.close_listbox()
    
    def show_listbox(self, matches):
        if self.listbox is None:
            self.listbox_frame = tk.Frame(self.master)
            self.listbox = tk.Listbox(self.listbox_frame, height=5)
            self.listbox.pack(fill=tk.BOTH, expand=True)
            self.listbox.bind('<Button-1>', self.on_listbox_select)
            
            x = self.winfo_x()
            y = self.winfo_y() + self.winfo_height()
            self.listbox_frame.place(x=x, y=y, width=self.winfo_width())
        
        self.listbox.delete(0, tk.END)
        for match in matches[:5]:
            self.listbox.insert(tk.END, match)
    
    def on_listbox_select(self, event):
        if self.listbox:
            selection = self.listbox.curselection()
            if selection:
                self.delete(0, tk.END)
                self.insert(0, self.listbox.get(selection[0]))
                self.close_listbox()
    
    def close_listbox(self):
        if self.listbox_frame:
            self.listbox_frame.destroy()
            self.listbox_frame = None
            self.listbox = None
    
    def on_focus_out(self, event):
        self.after(200, self.close_listbox)


class SimplePDFOrganizerGUI:
    """Simple GUI for adding cover pages to PDFs"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Cover Page Adder")
        self.root.geometry("700x500")
        
        self.organizer = SimplePDFOrganizer()
        
        self.setup_ui()
        self.load_saved_values()
    
    def setup_ui(self):
        """Setup the user interface"""
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        row = 0
        
        # Title
        title_label = ttk.Label(main_frame, text="📄 PDF Cover Page Adder", 
                               font=('Arial', 18, 'bold'))
        title_label.grid(row=row, column=0, columnspan=3, pady=(0, 10))
        row += 1
        
        desc = ttk.Label(main_frame, 
                        text="Add a professional cover page to any PDF",
                        font=('Arial', 10))
        desc.grid(row=row, column=0, columnspan=3, pady=(0, 20))
        row += 1
        
        # Input PDF
        ttk.Label(main_frame, text="Input PDF:", font=('Arial', 10, 'bold')).grid(
            row=row, column=0, sticky=tk.W, pady=5)
        self.input_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.input_var, width=50).grid(
            row=row, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(main_frame, text="Browse...", 
                  command=self.browse_input).grid(row=row, column=2, padx=5)
        row += 1
        
        # Output PDF
        ttk.Label(main_frame, text="Output PDF:", font=('Arial', 10, 'bold')).grid(
            row=row, column=0, sticky=tk.W, pady=5)
        self.output_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.output_var, width=50).grid(
            row=row, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(main_frame, text="Browse...", 
                  command=self.browse_output).grid(row=row, column=2, padx=5)
        row += 1
        
        # Separator
        ttk.Separator(main_frame, orient='horizontal').grid(
            row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=20)
        row += 1
        
        # Cover Page Details
        details_label = ttk.Label(main_frame, text="Cover Page Information", 
                                 font=('Arial', 12, 'bold'))
        details_label.grid(row=row, column=0, columnspan=3, sticky=tk.W, pady=(0, 10))
        row += 1
        
        # Person Name
        ttk.Label(main_frame, text="Person Name:*").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.name_var = tk.StringVar()
        self.name_entry = AutocompleteEntry(main_frame, textvariable=self.name_var, width=50)
        self.name_entry.grid(row=row, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=5)
        row += 1
        
        # Title
        ttk.Label(main_frame, text="Document Title:*").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.title_var = tk.StringVar()
        self.title_entry = AutocompleteEntry(main_frame, textvariable=self.title_var, width=50)
        self.title_entry.grid(row=row, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=5)
        row += 1
        
        # Subject
        ttk.Label(main_frame, text="Subject/Topic:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.subject_var = tk.StringVar()
        self.subject_entry = AutocompleteEntry(main_frame, textvariable=self.subject_var, width=50)
        self.subject_entry.grid(row=row, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=5)
        row += 1
        
        # Date
        ttk.Label(main_frame, text="Date:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        date_frame = ttk.Frame(main_frame)
        date_frame.grid(row=row, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=5)
        ttk.Entry(date_frame, textvariable=self.date_var, width=20).pack(side=tk.LEFT)
        ttk.Button(date_frame, text="Today", 
                  command=lambda: self.date_var.set(datetime.now().strftime("%Y-%m-%d"))).pack(
            side=tk.LEFT, padx=5)
        row += 1
        
        # Separator
        ttk.Separator(main_frame, orient='horizontal').grid(
            row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=20)
        row += 1
        
        # Action buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=3, pady=10)
        
        ttk.Button(button_frame, text="✨ Add Cover Page", 
                  command=self.add_cover_page,
                  style='Accent.TButton').pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Clear", 
                  command=self.clear_all).pack(side=tk.LEFT, padx=5)
        
        row += 1
        
        # Note
        note_label = ttk.Label(main_frame, 
                              text="* Required fields\nThe original PDF content will remain completely unchanged.",
                              font=('Arial', 8), foreground='gray')
        note_label.grid(row=row, column=0, columnspan=3, sticky=tk.W, pady=(10, 0))
    
    def browse_input(self):
        """Browse for input PDF"""
        filename = filedialog.askopenfilename(
            title="Select PDF",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if filename:
            self.input_var.set(filename)
            # Auto-suggest output filename
            if not self.output_var.get():
                input_path = Path(filename)
                output_path = input_path.parent / f"{input_path.stem}_with_cover.pdf"
                self.output_var.set(str(output_path))
    
    def browse_output(self):
        """Browse for output PDF"""
        filename = filedialog.asksaveasfilename(
            title="Save As",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if filename:
            self.output_var.set(filename)
    
    def load_saved_values(self):
        """Load saved values for autocomplete"""
        self.name_entry.update_completevalues(self.organizer.get_saved_names())
        self.title_entry.update_completevalues(self.organizer.get_saved_titles())
        self.subject_entry.update_completevalues(self.organizer.get_saved_subjects())
    
    def add_cover_page(self):
        """Add cover page to PDF"""
        # Validate inputs
        if not self.input_var.get():
            messagebox.showerror("Error", "Please select an input PDF file")
            return
        
        if not self.output_var.get():
            messagebox.showerror("Error", "Please specify an output PDF file")
            return
        
        if not self.name_var.get():
            messagebox.showerror("Error", "Please enter person name")
            return
        
        if not self.title_var.get():
            messagebox.showerror("Error", "Please enter document title")
            return
        
        if not Path(self.input_var.get()).exists():
            messagebox.showerror("Error", "Input PDF file not found")
            return
        
        try:
            result = self.organizer.add_cover_page(
                self.input_var.get(),
                self.output_var.get(),
                self.name_var.get(),
                self.title_var.get(),
                self.date_var.get(),
                self.subject_var.get()
            )
            
            # Reload saved values
            self.load_saved_values()
            
            messagebox.showinfo("Success", 
                              f"Cover page added successfully!\n\nOutput file:\n{result}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add cover page:\n\n{str(e)}")
    
    def clear_all(self):
        """Clear all input fields"""
        if messagebox.askyesno("Confirm", "Clear all fields?"):
            self.name_var.set("")
            self.title_var.set("")
            self.subject_var.set("")
            self.date_var.set(datetime.now().strftime("%Y-%m-%d"))


def main():
    """Run the GUI application"""
    root = tk.Tk()
    app = SimplePDFOrganizerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
