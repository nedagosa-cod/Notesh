import tkinter as tk

root = tk.Tk()
root.attributes("-toolwindow", True)
root.overrideredirect(True)
root.attributes("-topmost", True)
root.geometry("200x200")

def toggle():
    if root.winfo_viewable():
        root.withdraw()
    else:
        root.deiconify()
    root.after(2000, toggle)

root.after(2000, toggle)
root.after(10000, root.destroy)
root.mainloop()