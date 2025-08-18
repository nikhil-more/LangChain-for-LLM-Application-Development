from time import sleep
from screen_monitor import get_active_window_id, get_window_class, close_window, WEBSITE_SANCTIONS


def main():
    while True:
        win_id = get_active_window_id()
        if not win_id:
            print("[ERROR] Could not find active window")
            return

        win_class = get_window_class(win_id)
        if not win_class:
            print("[ERROR] Could not determine window class")
            return

        if win_class in WEBSITE_SANCTIONS.get_sanctioned_entity_names():
            close_window(win_id)
        else:
            print(f"[INFO] Active window is not a browser (class: {win_class}) — not closing.")

        # Sleep for 10 seconds
        sleep(10.0)
        print("\n----------------------------------------------\n")

if __name__ == "__main__":
    main()
