import tkinter as tk
import ctypes

VK_XBUTTON1 = 0x05
VK_XBUTTON2 = 0x06
VK_CONTROL = 0x11

root = tk.Tk()
root.geometry("200x200")
root.overrideredirect(True)
lbl = tk.Label(root, text="Hover me")
lbl.pack()

prev_mb4 = False
is_dragging = False

def check_keys():
    global prev_mb4, is_dragging
    mb4_state = ctypes.windll.user32.GetAsyncKeyState(VK_XBUTTON1) & 0x8000
    mb5_state = ctypes.windll.user32.GetAsyncKeyState(VK_XBUTTON2) & 0x8000
    
    is_mb_pressed = mb4_state or mb5_state
    
    if is_mb_pressed and not prev_mb4:
        x, y = root.winfo_pointerx(), root.winfo_pointery()
        widget = root.winfo_containing(x, y)
        if widget:
            print("MB4/5 pressed over window!")
    
    prev_mb4 = is_mb_pressed
    
    ctrl_state = ctypes.windll.user32.GetAsyncKeyState(VK_CONTROL) & 0x8000
    if ctrl_state:
        width = root.winfo_width()
        height = root.winfo_height()
        x = root.winfo_pointerx() - (width // 2)
        y = root.winfo_pointery() - 15
        root.geometry(f"+{x}+{y}")
        is_dragging = True
    else:
        is_dragging = False
        
    root.after(15, check_keys)

check_keys()
root.after(5000, root.destroy)
root.mainloop()