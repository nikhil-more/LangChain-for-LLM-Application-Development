from usage_tracker import TrackerWindow, WindowTracker
from screeninfo import get_monitors
import threading
import time
from screen_monitor import load_application_configuration

def start_monitor_window(monitor, tracker):
    TrackerWindow(monitor, tracker)

def run_tracker(tracker : WindowTracker):
    # Start UI windows for all monitors
    monitors = get_monitors()
    for mon in monitors:
        threading.Thread(target=start_monitor_window, args=(mon, tracker), daemon=True).start()

    # Background update loop
    last_time = time.time()
    while True:
        now = time.time()
        delta = now - last_time
        last_time = now

        tracker.update(delta)
        time.sleep(1)

if __name__ == "__main__":
    try:
        load_application_configuration()

        tracker = WindowTracker()
        run_tracker(tracker)
    except KeyboardInterrupt:
        tracker.save_data()
