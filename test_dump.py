import tkinter as tk
import json

root = tk.Tk()
t = tk.Text(root)
t.pack()

t.insert("1.0", "Hello ")
t.insert("end", "World\nLine 2")
t.tag_configure("bold", font=("Arial", 12, "bold"))
t.tag_add("bold", "1.0", "1.5")

cb = tk.Label(t, text="[ ]")
t.window_create("2.0", window=cb)

dumped = t.dump("1.0", "end - 1c")
print("Dumped:", dumped)

t2 = tk.Text(root)
t2.pack()

# Reconstruct
for key, value, index in dumped:
    if key == "text":
        t2.insert(index, value)
    elif key == "window":
        cb2 = tk.Label(t2, text="[ ]")
        t2.window_create(index, window=cb2)

tags_start = {}
for key, value, index in dumped:
    if key == "tagon":
        if value not in tags_start:
            tags_start[value] = []
        tags_start[value].append(index)
    elif key == "tagoff":
        if value in tags_start and tags_start[value]:
            start_idx = tags_start[value].pop(0)
            t2.tag_configure(value, font=("Arial", 12, "bold"))
            t2.tag_add(value, start_idx, index)

print("Reconstructed!")
root.after(1000, root.destroy)
root.mainloop()