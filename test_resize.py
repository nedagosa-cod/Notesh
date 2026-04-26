import tkinter as tk

root = tk.Tk()
root.geometry("300x300")
root.overrideredirect(True)

bg = tk.Frame(root, bg="black")
bg.pack(fill="both", expand=True)

border_thickness = 4
border_color = "red"

resizer_top = tk.Frame(root, bg=border_color, cursor="size_ns")
resizer_bottom = tk.Frame(root, bg=border_color, cursor="size_ns")
resizer_left = tk.Frame(root, bg=border_color, cursor="size_we")
resizer_right = tk.Frame(root, bg=border_color, cursor="size_we")
resizer_nw = tk.Frame(root, bg=border_color, cursor="size_nw_se")
resizer_ne = tk.Frame(root, bg=border_color, cursor="size_ne_sw")
resizer_sw = tk.Frame(root, bg=border_color, cursor="size_ne_sw")
resizer_se = tk.Frame(root, bg=border_color, cursor="size_nw_se")

resizer_top.place(x=border_thickness, y=0, relwidth=1.0, width=-2*border_thickness, height=border_thickness)
resizer_bottom.place(x=border_thickness, rely=1.0, y=-border_thickness, relwidth=1.0, width=-2*border_thickness, height=border_thickness)
resizer_left.place(x=0, y=border_thickness, relheight=1.0, height=-2*border_thickness, width=border_thickness)
resizer_right.place(relx=1.0, x=-border_thickness, y=border_thickness, relheight=1.0, height=-2*border_thickness, width=border_thickness)

resizer_nw.place(x=0, y=0, width=border_thickness, height=border_thickness)
resizer_ne.place(relx=1.0, x=-border_thickness, y=0, width=border_thickness, height=border_thickness)
resizer_sw.place(x=0, rely=1.0, y=-border_thickness, width=border_thickness, height=border_thickness)
resizer_se.place(relx=1.0, x=-border_thickness, rely=1.0, y=-border_thickness, width=border_thickness, height=border_thickness)

def start_edge_resize(event, side):
    global _start_x, _start_y, _start_w, _start_h, _start_wx, _start_wy
    _start_x = event.x_root
    _start_y = event.y_root
    _start_w = root.winfo_width()
    _start_h = root.winfo_height()
    _start_wx = root.winfo_x()
    _start_wy = root.winfo_y()

def do_edge_resize(event, side):
    dx = event.x_root - _start_x
    dy = event.y_root - _start_y
    new_w = _start_w
    new_h = _start_h
    new_x = _start_wx
    new_y = _start_wy
    min_w = 100
    min_h = 100
    if "e" in side: new_w = max(min_w, _start_w + dx)
    if "w" in side:
        new_w = max(min_w, _start_w - dx)
        if new_w > min_w: new_x = _start_wx + dx
        else: new_x = _start_wx + _start_w - min_w
    if "s" in side: new_h = max(min_h, _start_h + dy)
    if "n" in side:
        new_h = max(min_h, _start_h - dy)
        if new_h > min_h: new_y = _start_wy + dy
        else: new_y = _start_wy + _start_h - min_h
    root.geometry(f"{new_w}x{new_h}+{new_x}+{new_y}")

for edge, side in [(resizer_top, "n"), (resizer_bottom, "s"), 
                   (resizer_left, "w"), (resizer_right, "e"),
                   (resizer_nw, "nw"), (resizer_ne, "ne"),
                   (resizer_sw, "sw"), (resizer_se, "se")]:
    edge.bind("<ButtonPress-1>", lambda e, s=side: start_edge_resize(e, s))
    edge.bind("<B1-Motion>", lambda e, s=side: do_edge_resize(e, s))

btn = tk.Button(bg, text="Quit", command=root.destroy)
btn.pack(pady=50)

root.after(2000, root.destroy)
root.mainloop()