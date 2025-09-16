import os
import threading
import platform
import subprocess
import tkinter as tk
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import filedialog
from tkinter import PhotoImage
from docx2pdf import convert as docx_to_pdf
from pdf2docx import Converter
from tkinterdnd2 import DND_FILES, TkinterDnD

# --- Hidden config file ---
HOME_DIR = os.path.expanduser("~")
CONFIG_FILE = os.path.join(HOME_DIR, ".pdf_converter_config.txt")

# --- Default settings ---
settings = {
    "theme": "darkly",
    "notify_sound": True,
    "drag_drop_enabled": True,
    "output_folder": "",
    "recent_files": []
}

# --- Load config ---
if os.path.exists(CONFIG_FILE):
    try:
        with open(CONFIG_FILE, "r") as f:
            for line in f:
                key, val = line.strip().split("=",1)
                if key in settings:
                    if key == "recent_files":
                        settings[key] = val.split('|') if val else []
                    elif val.lower() in ["true","false"]:
                        settings[key] = val.lower() == "true"
                    else:
                        settings[key] = val
    except:
        pass

def save_config():
    with open(CONFIG_FILE, "w") as f:
        for key, val in settings.items():
            if key == "recent_files":
                f.write(f"{key}={'|'.join(val)}\n")
            else:
                f.write(f"{key}={val}\n")

# --- Helper functions ---
def set_status(message, color="info"):
    status_var.set(message)
    status_label.configure(bootstyle=color)

def select_file(file_path=None):
    global last_converted_file
    if not file_path:
        file_path = filedialog.askopenfilename(
            filetypes=[
                ("Word files", "*.docx *.doc"),
                ("PDF files", "*.pdf"),
                ("All files", "*.*")
            ]
        )
    if file_path:
        entry_var.set(file_path)
        set_status(f"📂 Selected: {os.path.basename(file_path)}", "info")
        if button_frame.winfo_ismapped():
            button_frame.pack_forget()
        if file_path.lower().endswith(".pdf"):
            pdf_warning_label.pack(pady=(5,10))
        else:
            pdf_warning_label.pack_forget()

def open_file(path):
    if not path or not os.path.exists(path):
        set_status("❌ File does not exist.", "danger")
        return
    try:
        if platform.system() == "Windows":
            os.startfile(path)
        elif platform.system() == "Darwin":
            subprocess.call(["open", path])
        else:
            subprocess.call(["xdg-open", path])
    except Exception as e:
        set_status(f"❌ Could not open file:\n{e}", "danger")

def open_file_location(path):
    if not path or not os.path.exists(path):
        set_status("❌ File does not exist.", "danger")
        return
    folder = os.path.dirname(path)
    try:
        if platform.system() == "Windows":
            os.startfile(folder)
        elif platform.system() == "Darwin":
            subprocess.call(["open", folder])
        else:
            subprocess.call(["xdg-open", folder])
    except Exception as e:
        set_status(f"❌ Could not open folder:\n{e}", "danger")

def run_conversion():
    global last_converted_file
    file_path = entry_var.get()
    if not file_path or not os.path.exists(file_path):
        set_status("❌ Please select a valid file.", "danger")
        progress.stop()
        progress.pack_forget()
        return
    try:
        output_dir = settings["output_folder"] if settings["output_folder"] else os.path.dirname(file_path)
        if file_path.lower().endswith(".docx"):
            output_file = os.path.join(output_dir, os.path.basename(os.path.splitext(file_path)[0] + ".pdf"))
            docx_to_pdf(file_path, output_file)
            last_converted_file = output_file
            set_status(f"✅ Word → PDF:\n{os.path.basename(last_converted_file)}", "success")
        elif file_path.lower().endswith(".pdf"):
            output_file = os.path.join(output_dir, os.path.basename(os.path.splitext(file_path)[0] + ".docx"))
            cv = Converter(file_path)
            cv.convert(output_file, start=0, end=None)
            cv.close()
            last_converted_file = output_file
            set_status(f"✅ PDF → Word:\n{os.path.basename(last_converted_file)}", "success")
        else:
            set_status("⚠️ Only .docx and .pdf are supported.", "warning")
            return

        # Update recent files
        if last_converted_file:
            if last_converted_file in settings["recent_files"]:
                settings["recent_files"].remove(last_converted_file)
            settings["recent_files"].insert(0, last_converted_file)
            if len(settings["recent_files"]) > 5:
                settings["recent_files"] = settings["recent_files"][:5]
            save_config()
            recent_files_combo['values'] = settings["recent_files"]

        if settings["notify_sound"]:
            root.bell()

        if not button_frame.winfo_ismapped():
            button_frame.pack(pady=10)
            open_button.pack(side=LEFT, padx=5)
            open_location_button.pack(side=LEFT, padx=5)

    except Exception as e:
        set_status(f"❌ Conversion failed:\n{e}", "danger")
    finally:
        progress.stop()
        progress.pack_forget()

def convert_file():
    set_status("⏳ Converting, please wait...", "info")
    progress.pack(pady=10)
    progress.start()
    threading.Thread(target=run_conversion, daemon=True).start()

# --- Drag & Drop simplified ---
def drop(event):
    if settings["drag_drop_enabled"]:
        files = root.tk.splitlist(event.data)
        if files:
            select_file(files[0])

def drag_enter(event):
    pass

def drag_leave(event):
    pass

# --- Theme & Settings functions ---
def change_theme(theme_name):
    style.theme_use(theme_name)
    settings["theme"] = theme_name
    save_config()
    theme_select.set(theme_name)

def update_setting(key, value):
    settings[key] = value
    save_config()

def choose_output_folder():
    folder = filedialog.askdirectory()
    if folder:
        output_folder_var.set(folder)
        update_setting("output_folder", folder)

def reset_output_folder():
    output_folder_var.set("")
    update_setting("output_folder", "")

# --- Tooltips ---
def create_tooltip(widget, text):
    tooltip = tk.Toplevel(widget)
    tooltip.wm_overrideredirect(True)
    tooltip.withdraw()
    label = tk.Label(tooltip, text=text, background="#ffffe0", relief="solid", borderwidth=1)
    label.pack()
    def enter(event):
        x = event.widget.winfo_rootx() + 20
        y = event.widget.winfo_rooty() + 20
        tooltip.wm_geometry(f"+{x}+{y}")
        tooltip.deiconify()
    def leave(event):
        tooltip.withdraw()
    widget.bind("<Enter>", enter)
    widget.bind("<Leave>", leave)

# --- GUI ---
root = TkinterDnD.Tk()
style = tb.Style(theme=settings["theme"])
root.title("file4py")
root.geometry("550x390")
root.resizable(False, False)

# --- icon ---
icon_img = PhotoImage(file="C:/Users/jonny/Desktop/PROJECTS/New Works 2025-26/pdf4py/python-file.png")
root.iconphoto(True, icon_img)

entry_var = tk.StringVar()
status_var = tk.StringVar(value="Select a file to start.")
last_converted_file = None
output_folder_var = tk.StringVar(value=settings["output_folder"])

# --- Frame switching ---
def show_frame(frame_to_show):
    for f in [main_frame, settings_frame]:
        f.pack_forget()
    frame_to_show.pack(fill="both", expand=True)

# --- Main Frame ---
main_frame = tb.Frame(root)
main_frame.pack(fill="both", expand=True)

# Top Frame
top_frame = tb.Frame(main_frame)
top_frame.pack(fill="x", padx=10, pady=(10,0))
tb.Button(top_frame, text="⚙ Settings", bootstyle="secondary", command=lambda: show_frame(settings_frame)).pack(side=RIGHT)

# Header label
tb.Label(main_frame, text="Select a Word (.docx) or PDF file:", bootstyle="primary",
         font=("Helvetica", 16, "bold"), wraplength=500, justify="center", padding=(10,10)).pack(pady=(10,10))

# Entry
entry = tk.Entry(main_frame, textvariable=entry_var, width=50, font=("Helvetica",12))
entry.pack(pady=(0,15), ipady=4)

# Buttons
browse_button = tb.Button(main_frame, text="Browse", command=select_file, bootstyle="primary", width=20)
browse_button.pack(pady=(0,8))
create_tooltip(browse_button, "Select a Word or PDF file to convert")

convert_button = tb.Button(main_frame, text="Convert", command=convert_file, bootstyle="success", width=20)
convert_button.pack(pady=(0,15))
create_tooltip(convert_button, "Convert the selected file")

# PDF warning
pdf_warning_label = tb.Label(main_frame, text="⚠️ PDF → Word may not preserve formatting perfectly.",
                             bootstyle="warning", font=("Helvetica", 10, "italic"), wraplength=500, justify="center")

# Open file buttons
button_frame = tb.Frame(main_frame)
open_button = tb.Button(button_frame, text="Open File", command=lambda: open_file(last_converted_file), bootstyle="info", width=20)
open_location_button = tb.Button(button_frame, text="Open File Location", command=lambda: open_file_location(last_converted_file), bootstyle="secondary", width=20)
create_tooltip(open_button, "Open the converted file")
create_tooltip(open_location_button, "Open folder containing the converted file")

# Progress bar
progress = tb.Progressbar(main_frame, mode="indeterminate", length=400, bootstyle="info-striped")

# Status label
status_label = tb.Label(main_frame, textvariable=status_var, wraplength=500, justify="center", bootstyle="info")
status_label.pack(pady=(10,15))

# --- Settings Frame ---
settings_frame = tb.Frame(root)
tb.Button(settings_frame, text="← Back", bootstyle="secondary", command=lambda: show_frame(main_frame)).pack(pady=10)

# Theme
tb.Label(settings_frame, text="Theme:", font=("Helvetica",10,"bold")).pack(anchor="w", padx=20)
theme_select = tb.Combobox(settings_frame, values=style.theme_names(), width=20, state="readonly")
theme_select.pack(anchor="w", padx=20, pady=(0,5))
theme_select.set(settings["theme"])
theme_select.bind("<<ComboboxSelected>>", lambda e: change_theme(theme_select.get()))

# Notifications
notif_var = tk.BooleanVar(value=settings["notify_sound"])
tb.Checkbutton(settings_frame, text="Sound alert after conversion", variable=notif_var,
               bootstyle="success-round-toggle",
               command=lambda: update_setting("notify_sound", notif_var.get())).pack(anchor="w", padx=20, pady=5)

# Drag & Drop toggle only
drag_var = tk.BooleanVar(value=settings["drag_drop_enabled"])
tb.Checkbutton(settings_frame, text="Enable Drag & Drop", variable=drag_var,
               bootstyle="success-round-toggle",
               command=lambda: update_setting("drag_drop_enabled", drag_var.get())).pack(anchor="w", padx=20, pady=5)

# Output folder
tb.Label(settings_frame, text="Output folder:").pack(anchor="w", padx=20, pady=(10,0))
output_entry = tk.Entry(settings_frame, textvariable=output_folder_var, width=40)
output_entry.pack(anchor="w", padx=20, pady=(0,5))
folder_frame = tb.Frame(settings_frame)
folder_frame.pack(anchor="w", padx=20, pady=(0,10))
tb.Button(folder_frame, text="Browse...", bootstyle="primary", command=choose_output_folder).pack(side=LEFT)
tb.Button(folder_frame, text="Default Folder", bootstyle="secondary", command=reset_output_folder).pack(side=LEFT, padx=5)

# Recent Files dropdown
tb.Label(settings_frame, text="Recent Files:", font=("Helvetica",10,"bold")).pack(anchor="w", padx=20, pady=(10,0))
recent_files_combo = tb.Combobox(settings_frame, values=settings["recent_files"], width=50, state="readonly")
recent_files_combo.pack(anchor="w", padx=20, pady=(0,10))

def select_recent(event):
    file_path = recent_files_combo.get()
    if file_path and os.path.exists(file_path):
        entry_var.set(file_path)
        set_status(f"📂 Selected recent file: {os.path.basename(file_path)}", "info")
        if file_path.lower().endswith(".pdf"):
            pdf_warning_label.pack(pady=(5,10))
        else:
            pdf_warning_label.pack_forget()
        if button_frame.winfo_ismapped():
            button_frame.pack_forget()

recent_files_combo.bind("<<ComboboxSelected>>", select_recent)

# --- Drag & Drop binding ---
root.drop_target_register(DND_FILES)
root.dnd_bind('<<Drop>>', drop)
root.dnd_bind('<<DragEnter>>', drag_enter)
root.dnd_bind('<<DragLeave>>', drag_leave)

root.mainloop()
