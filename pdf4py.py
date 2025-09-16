import os
import threading
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import filedialog
from docx2pdf import convert as docx_to_pdf
from pdf2docx import Converter

def set_status(message, color="info"):
    status_var.set(message)
    status_label.configure(bootstyle=color)

def select_file():
    file_path = filedialog.askopenfilename(
        filetypes=[
            ("files4py", "*.docx *.doc *.pdf"),
            ("Word files", "*.docx *.doc"),
            ("PDF files", "*.pdf"),
            ("All files", "*.*")
        ]
    )
    if file_path:
        entry_var.set(file_path)
        set_status(f"📂 Selected: {os.path.basename(file_path)}", "info")

def run_conversion():
    file_path = entry_var.get()
    if not file_path or not os.path.exists(file_path):
        set_status("❌ Please select a valid file.", "danger")
        progress.stop()
        progress.pack_forget()
        return

    try:
        if file_path.endswith(".docx"):
            docx_to_pdf(file_path)
            set_status(f"✅ Word → PDF:\n{os.path.basename(file_path)}", "success")

        elif file_path.endswith(".pdf"):
            output_file = os.path.splitext(file_path)[0] + ".docx"
            cv = Converter(file_path)
            cv.convert(output_file, start=0, end=None)
            cv.close()
            set_status(f"✅ PDF → Word:\n{os.path.basename(output_file)}", "success")

        else:
            set_status("⚠️ Only .docx and .pdf are supported.", "warning")

    except Exception as e:
        set_status(f"❌ Conversion failed:\n{e}", "danger")

    finally:
        progress.stop()
        progress.pack_forget()

def convert_file():
    set_status("⏳ Converting, please wait...", "info")
    progress.pack(pady=5)
    progress.start()
    threading.Thread(target=run_conversion, daemon=True).start()

# Modern window
root = tb.Window(themename="superhero")  # try "cosmo", "flatly", "morph", "darkly"
root.title("file4py")
root.geometry("500x250")

entry_var = tb.StringVar()
status_var = tb.StringVar(value="Select a file to start.")

tb.Label(root, text="Select a Word (.docx) or PDF file:", bootstyle="primary",font=16).pack(pady=7)
tb.Entry(root, textvariable=entry_var, width=55).pack(padx=10, pady=5)
tb.Button(root, text="Browse", command=select_file, bootstyle="primary").pack(pady=5)
tb.Button(root, text="Convert", command=convert_file, bootstyle="success").pack(pady=10)

progress = tb.Progressbar(root, mode="indeterminate", length=350, bootstyle="info-striped")

status_label = tb.Label(root, textvariable=status_var, wraplength=480, justify="center", bootstyle="info")
status_label.pack(pady=10)

root.mainloop()
