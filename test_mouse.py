import tkinter as tk

root = tk.Tk()
root.geometry("200x200")

def on_click(event):
    print("Clicked button:", event.num)

for i in range(1, 10):
    root.bind(f"<Button-{i}>", on_click)

root.after(5000, root.destroy)
root.mainloop()