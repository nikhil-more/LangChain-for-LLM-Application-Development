import subprocess
import json
import os
from Model.sanction_info import Sanctions

WEBSITE_SANCTIONS = Sanctions()

APP_SANCTIONS = Sanctions()

APPLICATION_CONFIGURATION_FILE_PATH = "./application_configuration.json"

def load_application_configuration():
    if not os.path.exists(APPLICATION_CONFIGURATION_FILE_PATH):
        return
    try:
        with open(APPLICATION_CONFIGURATION_FILE_PATH, "r") as f:
            data = json.load(f)
            tracking_details = data["tracking_details"]
            
            load_website_sanctions(tracking_details["websites"])
            load_app_sanctions(tracking_details["applications"])

    except Exception as e:
        print(f"[Error Loading Application Configurations] {e}")

def load_website_sanctions(tracking_details):
    WEBSITE_SANCTIONS.load_sanctions(tracking_details)

def load_app_sanctions(tracking_details):
    APP_SANCTIONS.load_sanctions(tracking_details)

def get_visible_windows():
    try:
        ids = subprocess.check_output(
            ["xdotool", "search", "--onlyvisible", "--name", ".*"],
            stderr=subprocess.DEVNULL
        ).decode().split()
        return ids
    except Exception:
        return []

def get_window_geometry(wid):
    try:
        geom = subprocess.check_output(
            ["xdotool", "getwindowgeometry", "--shell", wid],
            stderr=subprocess.DEVNULL
        ).decode().splitlines()
        geom_dict = dict(line.split("=") for line in geom)
        return {
            "x": int(geom_dict["X"]),
            "y": int(geom_dict["Y"])
        }
    except Exception:
        return None

def get_window_title(wid):
    try:
        title = subprocess.check_output(
            ["xdotool", "getwindowname", wid],
            stderr=subprocess.DEVNULL
        ).decode().strip()
        return title if title else None
    except Exception:
        return None

def get_active_window_id():
    try:
        win_id = subprocess.check_output(["xdotool", "getactivewindow"]).decode().strip()
        return win_id
    except subprocess.CalledProcessError:
        return None

def get_window_class(win_id):
    try:
        xprop_output = subprocess.check_output(["xprop", "-id", win_id, "WM_CLASS"]).decode()
        # Example output: WM_CLASS(STRING) = "Navigator", "firefox"
        if "WM_CLASS" in xprop_output:
            return xprop_output.split(",")[-1].strip().strip('"').lower()
    except subprocess.CalledProcessError:
        return None

def close_window(win_id):
    try:
        subprocess.call(["xdotool", "windowclose", win_id])
        print(f"[INFO] Closed window ID {win_id}")
    except Exception as e:
        print(f"[ERROR] {e}")

def is_tracked(title):
    if not title:
        return False
    title = title.lower()
    return any(keyword in title for keyword in APP_SANCTIONS.get_sanctioned_entity_names())