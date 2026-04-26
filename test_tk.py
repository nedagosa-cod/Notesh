import tkinter as tk

root = tk.Tk()
t = tk.Text(root)
t.pack()

def insert_cb():
    cb = tk.Checkbutton(t)
    
    def on_check():
        for key, value, index in t.dump("1.0", "end", window=True):
            if value == str(cb):
                print(f"Found cb at {index}")
                t.delete(f"{index} linestart", f"{index} lineend + 1c")
                break
        cb.destroy()
        
    cb.config(command=on_check)
    t.window_create(tk.INSERT, window=cb)
    t.insert(tk.INSERT, " Task text here\n")
    
    # Trigger it programmatically
    root.after(500, on_check)

insert_cb()
root.after(1000, root.destroy)
root.mainloop()