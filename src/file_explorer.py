import tkinter as tk
from tkinter import filedialog

def select_file():
  root = tk.Tk()
  root.withdraw()

  root.attributes("-topmost", True)

  file_path = filedialog.askopenfilename(
      title="Select a file",
      filetypes=[
          ("Bibtex files", "*.bibtex"),
      ],
  )

  root.destroy()

  return file_path