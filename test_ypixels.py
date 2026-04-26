import tkinter as tk

root = tk.Tk()
t = tk.Text(root, height=5)
t.pack()

for i in range(20):
    t.insert("end", f"Line {i} - some text\n")

root.update_idletasks()
pixels = t.count("1.0", "15.0", "ypixels")
print("pixels:", pixels)

root.after(1000, root.destroy)
root.mainloop()