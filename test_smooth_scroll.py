import tkinter as tk

root = tk.Tk()
t = tk.Text(root, height=5)
t.pack()

for i in range(20):
    t.insert("end", f"Line {i} - some text\n")

def scroll_smoothly(steps=20):
    if steps > 0:
        t.yview_scroll(1, "pixels")
        root.after(10, scroll_smoothly, steps-1)

b = tk.Button(root, text="Scroll 1 line smoothly", command=lambda: scroll_smoothly(20))
b.pack()

root.after(1000, lambda: scroll_smoothly(20))
root.after(2000, root.destroy)
root.mainloop()