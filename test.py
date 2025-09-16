import tkinter as tk
from tkinterdnd2 import DND_FILES, TkinterDnD

# Use TkinterDnD root
root = TkinterDnD.Tk()
root.title("Drag & Drop Test")
root.geometry("400x200")

# Standard Tk Entry for DnD
entry_var = tk.StringVar()
entry = tk.Entry(root, textvariable=entry_var, width=50)
entry.pack(pady=50, padx=10)

# Register as drop target
entry.drop_target_register(DND_FILES)

# Bind drop event
def drop(event):
    files = root.tk.splitlist(event.data)
    if files:
        entry_var.set(files[0])  # pick first file
        print("Dropped:", files[0])

entry.dnd_bind('<<Drop>>', drop)

root.mainloop()
