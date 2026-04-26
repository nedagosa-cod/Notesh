import tkinter as tk

root = tk.Tk()
t = tk.Text(root)
t.pack()

t.tag_configure("bold", font=("Arial", 12, "bold"))
t.insert("1.0", "Hello ", "bold")
t.insert("end", "World")

root.mainloop()