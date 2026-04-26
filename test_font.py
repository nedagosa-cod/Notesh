import tkinter as tk
from tkinter import font

root = tk.Tk()
t = tk.Text(root, height=5, font=("Arial", 12))
t.pack()

f = font.Font(font=t['font'])
print("linespace:", f.metrics("linespace"))

root.after(1000, root.destroy)
root.mainloop()