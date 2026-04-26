import tkinter as tk

root = tk.Tk()
t = tk.Text(root, height=5, font=("Arial", 12))
t.pack()

for i in range(20):
    t.insert("end", f"Line {i} - some text\n")

root.update_idletasks()

info1 = t.dlineinfo("1.0")
info2 = t.dlineinfo("2.0")

print("info1:", info1)
print("info2:", info2)

if info2:
    pixels_to_scroll = info2[1] - info1[1]
    print("pixels to scroll:", pixels_to_scroll)
else:
    print("info2 not visible")

root.after(1000, root.destroy)
root.mainloop()