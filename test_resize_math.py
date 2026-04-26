import tkinter as tk

root = tk.Tk()
root.geometry("200x200")
top_frame = tk.Frame(root, height=50, bg="blue")
top_frame.pack(fill="x")
t = tk.Text(root)
t.pack(fill="both", expand=True)

for i in range(20):
    t.insert("end", f"Line {i} - some text\n")

def resize_to_line_5():
    root.update_idletasks()
    non_text = root.winfo_height() - t.winfo_height()
    
    top_idx = t.index("@0,0")
    target_idx = "6.0" # line 5
    
    pixels = t.count(top_idx, target_idx, "ypixels")
    if pixels:
        text_h = pixels[0] + 30
        new_h = non_text + text_h
        root.geometry(f"{root.winfo_width()}x{new_h}")

root.after(1000, resize_to_line_5)
root.after(3000, root.destroy)
root.mainloop()