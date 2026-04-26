import tkinter as tk

root = tk.Tk()
t = tk.Text(root, height=5, font=("Arial", 12))
t.pack()

for i in range(20):
    t.insert("end", f"Line {i} - some text\n")

root.update_idletasks()
info = t.dlineinfo("1.0")
print("dlineinfo:", info)

root.after(1000, root.destroy)
root.mainloop()