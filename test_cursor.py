import tkinter as tk

root = tk.Tk()
t = tk.Text(root)
t.pack()

btn = tk.Button(root, text="Toggle Cursor")
btn.pack()

hidden = False
def toggle():
    global hidden
    hidden = not hidden
    t.config(cursor="arrow" if hidden else "xterm")

btn.config(command=toggle)
root.mainloop()