import threading
import time
from datetime import date
from screen_monitor import get_visible_windows, get_window_geometry, get_window_title, is_tracked
import os
import json
import tkinter as tk

APP_FONT = ("Courier", 10, "bold")
TIMER_FONT = ("Courier", 10)
LINE_HEIGHT = 24
TITLE_HEIGHT = 35
MIN_WIDTH = 400

class WindowTracker:
    def __init__(self, storage_path="tracker_data.json"):
        self.visible_windows = {}
        self.lock = threading.Lock()
        self.storage_path = storage_path
        self.load_data()
        self.last_save = time.time()
        self.last_reset_check = date.today()

    def update(self, delta):
        current_date = date.today()
        if current_date != self.last_reset_check:
            self.reset_daily()
            self.last_reset_check = current_date

        current_windows = get_visible_windows()
        new_data = {}

        for wid in current_windows:
            geom = get_window_geometry(wid)
            if not geom:
                continue

            title = get_window_title(wid)
            if not title or not is_tracked(title):
                continue

            title = title.strip()
            if wid not in self.visible_windows:
                self.visible_windows[wid] = {"title": title, "seconds": 0}
            else:
                self.visible_windows[wid]["title"] = title

            self.visible_windows[wid]["seconds"] += delta
            new_data[wid] = self.visible_windows[wid]

        with self.lock:
            self.visible_windows = new_data

        if time.time() - self.last_save > 5:
            self.save_data()
            self.last_save = time.time()

    def get_display_data(self):
        with self.lock:
            return sorted(
                self.visible_windows.items(),
                key=lambda item: -item[1]["seconds"]
            )

    def save_data(self):
        try:
            with open(self.storage_path, "w") as f:
                json.dump({
                    "date": str(date.today()),
                    "windows": self.visible_windows
                }, f, indent=2)
        except Exception as e:
            print(f"[SAVE ERROR] {e}")

    def load_data(self):
        if not os.path.exists(self.storage_path):
            return
        try:
            with open(self.storage_path, "r") as f:
                data = json.load(f)
                if data.get("date") == str(date.today()):
                    self.visible_windows = data.get("windows", {})
                else:
                    self.archive_old_data(data)
        except Exception as e:
            print(f"[LOAD ERROR] {e}")

    def reset_daily(self):
        print("[INFO] Resetting data for new day.")
        # Save old data before clearing
        self.save_data()
        self.visible_windows = {}

    def archive_old_data(self, data):
        try:
            archive_name = f"tracker_data_{data.get('date', 'unknown')}.json"
            os.rename(self.storage_path, archive_name)
            print(f"[ARCHIVE] Previous day data saved as {archive_name}")
        except Exception as e:
            print(f"[ARCHIVE ERROR] {e}")

class TrackerWindow:
    def __init__(self, monitor, tracker: WindowTracker):
        self.monitor = monitor
        self.tracker = tracker
        self.position_right = True

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.9)
        self.root.configure(bg="black")

        self.frame = tk.Frame(self.root, bg="black")
        self.frame.pack(fill=tk.BOTH, expand=True)

        self.title_label = tk.Label(
            self.frame,
            text=f"🖥 Tracker",
            font=("Courier", 12, "bold"),
            fg="white",
            bg="black"
        )
        self.title_label.pack(pady=(5, 5))

        self.window_widgets = {}
        self.update_loop()
        self.root.mainloop()

    def update_loop(self):
        display_data = self.tracker.get_display_data()

        # Update or create rows
        existing_ids = set(self.window_widgets.keys())
        current_ids = set()

        for i, (wid, data) in enumerate(display_data):
            mins, secs = divmod(int(data["seconds"]), 60)
            time_str = f"⏱ {mins:02}:{secs:02}"
            title = data["title"]

            if wid not in self.window_widgets:
                frame = tk.Frame(self.frame, bg="black")
                frame.pack(fill=tk.X, pady=1, padx=10, anchor="w")

                time_label = tk.Label(
                    frame, text=time_str, width=9,
                    font=TIMER_FONT, fg="white", bg="#444444"
                )
                time_label.pack(side=tk.LEFT)

                title_label = tk.Label(
                    frame, text=title,
                    font=APP_FONT, fg="white", bg="#003366", anchor="w"
                )
                title_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))

                self.window_widgets[wid] = (frame, time_label, title_label)
            else:
                _, time_label, title_label = self.window_widgets[wid]
                time_label.config(text=time_str)
                title_label.config(text=title)

            current_ids.add(wid)

        # Remove stale
        for wid in existing_ids - current_ids:
            self.window_widgets[wid][0].destroy()
            del self.window_widgets[wid]

        # Resize window dynamically
        total_lines = len(display_data)
        total_height = TITLE_HEIGHT + LINE_HEIGHT * total_lines
        total_height = max(total_height, 50)

        max_width = max(
            MIN_WIDTH,
            max((len(data["title"]) for _, data in display_data), default=30) * 8 + 100
        )

        self.root.geometry(
            f"{max_width}x{total_height}+{self.compute_x(max_width)}+{self.compute_y(total_height)}"
        )

        # Bind mouse enter to toggle position
        self.root.bind("<Enter>", self.toggle_position)

        self.root.after(1000, self.update_loop)

    def compute_x(self, width):
        if self.position_right:
            return self.monitor.x + self.monitor.width - width - 10
        else:
            return self.monitor.x + 10

    def compute_y(self, height):
        return self.monitor.y + self.monitor.height - height - 10

    def toggle_position(self, event=None):
        self.position_right = not self.position_right
