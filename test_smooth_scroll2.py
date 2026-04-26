import tkinter as tk

root = tk.Tk()
t = tk.Text(root, height=5, font=("Arial", 12))
t.pack()

for i in range(20):
    t.insert("end", f"Line {i} - some text\n")

root.update_idletasks()

class Scroller:
    def __init__(self):
        self._scroll_steps = 0
        self._is_scrolling = False

    def start_scroll(self):
        # find linespace
        linespace = int(tk.font.Font(font=t['font']).metrics('linespace'))
        self._scroll_steps += linespace
        if not self._is_scrolling:
            self._is_scrolling = True
            self.process_smooth_scroll()

    def process_smooth_scroll(self):
        if self._scroll_steps > 0:
            step = min(self._scroll_steps, max(1, self._scroll_steps // 5))
            t.yview_scroll(step, "pixels")
            self._scroll_steps -= step
            root.after(15, self.process_smooth_scroll)
        else:
            self._is_scrolling = False

s = Scroller()
b = tk.Button(root, text="Scroll", command=s.start_scroll)
b.pack()

root.after(1000, s.start_scroll)
root.after(2000, root.destroy)
root.mainloop()