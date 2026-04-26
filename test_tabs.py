import tkinter as tk

root = tk.Tk()

tabs_frame = tk.Frame(root)
tabs_frame.pack(fill="x")

content_frame = tk.Frame(root)
content_frame.pack(expand=True, fill="both")

colors = ["red", "green", "blue"]
text_areas = {}

active_color = "red"

def switch_tab(color):
    global active_color
    text_areas[active_color].pack_forget()
    active_color = color
    text_areas[active_color].pack(expand=True, fill="both")

for c in colors:
    btn = tk.Button(tabs_frame, bg=c, width=3, command=lambda col=c: switch_tab(col))
    btn.pack(side="left")
    t = tk.Text(content_frame, bg="gray")
    t.insert("1.0", f"This is the {c} tab")
    text_areas[c] = t

text_areas[active_color].pack(expand=True, fill="both")

root.after(1000, lambda: switch_tab("green"))
root.after(2000, lambda: switch_tab("blue"))
root.after(3000, root.destroy)
root.mainloop()