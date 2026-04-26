import tkinter as tk

root = tk.Tk()
t = tk.Text(root, height=5)
t.pack()

for i in range(20):
    t.insert("end", f"Line {i}\n")

def scroll_down():
    # Make Line 5 the top line
    t.yview("6.0")

b = tk.Button(root, text="Scroll to Line 5", command=scroll_down)
b.pack()

root.after(1000, scroll_down)
root.after(2000, root.destroy)

root.mainloop()