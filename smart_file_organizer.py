"""
Smart File Organizer
--------------------

A Python desktop application built with Tkinter that helps users organize files 
within a selected folder by categorizing them based on file extensions. It also 
provides a storage analytics dashboard to visualize file distribution and sizes.

Features:
---------
1. **File Organization**
   - Categorizes files into predefined folders (Music, Videos, Images, Documents, Archives, Code, Executables, Misc).
   - Moves files into their respective category  folders.
   - Skips unknown file types and reports them.

2. **Storage Analytics Dashboard**
   - Displays a summary of file counts and total sizes per category.
   - Shows overall totals for files and storage usage.
   - Provides a clean, tabular view using Tkinter's Treeview widget.

3. **User Interface**
   - Simple GUI built with Tkinter.
   - Browse button to select target folder.
   - Action buttons to organize files or view analytics.
   - Confirmation and success dialogs for user feedback.

Functions:
----------
- browse_folder()`: Opens a folder selection dialog and stores the chosen path.
- get_valid_path()`: Validates the selected folder path.
- sort_by_extension()`: Organizes files into category folders based on extension.
- show_dashboard_window()`: Opens a new window showing storage analytics.
- format_size(size)`: Converts file sizes into human-readable units (KB, MB, GB, TB).

Usage:
------
Run the script directly. A GUI window will appear:
1. Select a target folder using the "Browse" button.
2. Click "Organize Files" to sort files into categories.
3. Click "View Storage Dashboard" to analyze file distribution.

Author:
-------
Angelo Perez
"""

import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk



# --- CONFIGURATION ---
# Dictionary mapping file categories to their extensions for organization
EXTENSION_CATEGORIES = {
    'Music': ['.mp3', '.wav', '.m4a', '.flac'],
    'Videos': ['.mp4', '.mkv', '.avi', '.mov', '.wmv'],
    'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp'],
    'Documents': ['.pdf', '.docx', '.txt', '.xlsx', '.pptx', '.doc'],
    'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz'],
    'Code': ['.py', '.html', '.css', '.js', '.cpp', '.java', '.c'],
    'Executables': ['.exe', '.msi', '.bat', '.sh'],
    'Misc': ['.json', '.log', '.aep', '.jar']
}

# --- FUNCTION DEFINITION ---
folder_path = None

# This is the command for the browse button in tkinter window
def browse_folder():
    global folder_path
    folder = filedialog.askdirectory()
    if folder:
        folder_path.set(folder)

# Checks if path exists in the computer
def get_valid_path():
    path = folder_path.get()
    if not path or not os.path.exists(path):
        messagebox.showwarning("Warning", "Please select a valid folder first!")
        return None
    return path


# ----------------------
# --- ORGANIZE FILES ---
# ----------------------
def sort_by_extension():
    path = get_valid_path()
    if not path: return

    confirm = messagebox.askyesno("Confirm", f"Organize files in:\n{path}\n\nContinue?")
    if not confirm: return

    # Will be used to display statistics after sorting
    count = 0
    skipped = 0

    # Iterate through files in the selected directory (top-level only)
    for filename in os.listdir(path):
        file_path = os.path.join(path, filename)
        if os.path.isdir(file_path):    
            continue

        _, ext = os.path.splitext(filename)
        ext = ext.lower()  # Extract and normalize file extension
        moved = False

        # Check if extension matches any category and move file to subfolder
        for category, extensions in EXTENSION_CATEGORIES.items():
            if ext in extensions:
                target_folder = os.path.join(path, category)
                os.makedirs(target_folder, exist_ok=True)
                try:
                    shutil.move(file_path, os.path.join(target_folder, filename))
                    count += 1
                    moved = True
                except Exception:
                    pass
                break

        if not moved:
            skipped += 1

    # This displays the statistics
    msg = f"Organization Complete!\n\nFiles Moved: {count}"
    if skipped > 0:
        msg += f"\nFiles Skipped (Unknown type): {skipped}"
    messagebox.showinfo("Success", msg)
    
    
    
# ------------------------------
# --- VIEW STORAGE DASHBOARD ---
# ------------------------------
def show_dashboard_window():
    path = get_valid_path()
    if not path: return

    # Storage dashboard window pop up
    dash_win = tk.Toplevel(root)
    dash_win.title("Storage Analytics Dashboard")
    dash_win.geometry("600x400")
    dash_win.configure(bg="#f0f0f0")

    tk.Label(dash_win, text="Storage Analytics", font=("Arial", 16, "bold"), bg="#f0f0f0").pack(pady=10)

    columns = ('category', 'count', 'size')
    tree = ttk.Treeview(dash_win, columns=columns, show='headings', height=10)
    style = ttk.Style()
    style.configure("Treeview.Heading", font=("Arial", 13, "bold"))
    tree.heading('category', text='Category', anchor="w")
    tree.heading('count', text='File Count', anchor="w")
    tree.heading('size', text='Total Size', anchor="w")
    tree.pack(padx=20, pady=10, fill='both', expand=True)


    total_size = 0
    total_files = 0
    # Initialize stats dict for categories and 'Others'
    stats = {cat: {'count': 0, 'size': 0} for cat in EXTENSION_CATEGORIES.keys()}
    stats['Others'] = {'count': 0, 'size': 0}

    # Recursively walk directory tree to gather file sizes and categorize
    for dirpath, _, filenames in os.walk(path):
        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            try:
                # Get file size and categorize based on parent directory name
                size = os.path.getsize(filepath)
                total_size += size
                total_files += 1
                found = False
                for cat in EXTENSION_CATEGORIES.keys():
                    if os.path.basename(dirpath) == cat:
                        stats[cat]['count'] += 1
                        stats[cat]['size'] += size
                        found = True
                        break
                if not found:
                    stats['Others']['count'] += 1
                    stats['Others']['size'] += size
            except Exception:
               continue
    tree.tag_configure("custom_font", font=("Helvetica", 12))   
    for cat, data in stats.items():
        if data['count'] > 0:
            tree.insert('', tk.END, values=(cat, data['count'], format_size(data['size'])), tags=("custom_font",))

    tree.insert('', tk.END, values=('------', '------', '------'), tags=("custom_font",))
    tree.insert('', tk.END, values=('TOTAL', total_files, format_size(total_size)), tags=('total'))
    tree.tag_configure('total', font=('Helvetica', 14, 'bold'), foreground='#2c3e50')

    tk.Button(dash_win, text="Close", command=dash_win.destroy, bg="#95a5a6", fg="white").pack(pady=10)

def format_size(size):
    # Convert bytes to human-readable size units (B, KB, MB, GB, TB)
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} TB"

# --- MAIN WINDOW ---
# Set up Tkinter GUI elements and start the app
root = tk.Tk()
root.title("Smart File Organizer")
root.geometry("500x400")

folder_path = tk.StringVar()

tk.Label(root, text="Smart File Organizer", font=("Arial", 20, "bold"), fg="#2c3e50").pack(pady=15)

frame_select = tk.Frame(root, pady=10)
frame_select.pack()
tk.Label(frame_select, text="Target Folder:", font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
tk.Entry(frame_select, textvariable=folder_path, width=30).pack(side=tk.LEFT, padx=5)
tk.Button(frame_select, text="Browse", command=browse_folder).pack(side=tk.LEFT, padx=5)

control_frame = tk.LabelFrame(root, text="Actions", font=("Arial", 12, "bold"), padx=20, pady=20)
control_frame.pack(expand=True, pady=20, fill="both", padx=20)

tk.Button(control_frame, text="Organize Files", command=sort_by_extension,
          bg="#3498db", fg="white", font=("Arial", 11, "bold"), height=2).pack(fill="both", expand=True, pady=8)

tk.Button(control_frame, text="View Storage Dashboard", command=show_dashboard_window,
          bg="#2ecc71", fg="white", font=("Arial", 11, "bold"), height=2).pack(fill="both", expand=True, pady=8)

tk.Label(root, text="Made with ❤︎", font=("Arial", 9), fg="#7f8c8d").pack(side='bottom')

root.mainloop()