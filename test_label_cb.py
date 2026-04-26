import tkinter as tk
from tkinter import font

root = tk.Tk()
t = tk.Text(root, bg="#1e1e1e", fg="white", font=("Comic Sans MS", 12))
t.pack()

strike_font = font.Font(family="Comic Sans MS", size=12, overstrike=1)
t.tag_configure("strike", font=strike_font)
t.tag_configure("fade", foreground="#666666")

def insert_checkbox():
    cb_label = tk.Label(t, text="☐", bg="#1e1e1e", fg="white", font=("Segoe UI", 12), cursor="hand2")
    
    def on_check(event):
        cb_label.config(text="☑", fg="#888888")
        for key, value, index in t.dump("1.0", "end", window=True):
            if value == str(cb_label):
                line_start = f"{index} linestart"
                line_end = f"{index} lineend"
                t.tag_add("strike", line_start, line_end)
                t.tag_add("fade", line_start, line_end)
                
                def remove_line():
                    try:
                        t.delete(line_start, f"{line_end} + 1c")
                        cb_label.destroy()
                    except Exception as e:
                        print(e)
                root.after(300, remove_line)
                break
                
    cb_label.bind("<Button-1>", on_check)
    
    idx = t.index("insert linestart")
    t.window_create(idx, window=cb_label)
    t.insert(idx, " ")

t.insert("1.0", "Here is a list:\n")
insert_checkbox()
t.insert("insert", "Item 1\n")
insert_checkbox()
t.insert("insert", "Item 2\n")

# Auto click for testing
def simulate_click():
    # find first label and click
    for key, value, index in t.dump("1.0", "end", window=True):
        widget = t.nametowidget(value)
        widget.event_generate("<Button-1>")
        break

root.after(500, simulate_click)
root.after(1500, root.destroy)
root.mainloop()