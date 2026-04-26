import tkinter as tk

master = tk.Tk()
master.withdraw() # Hide master, never shows up in taskbar

root = tk.Toplevel(master)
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
root.after(10000, master.destroy)
master.mainloop()