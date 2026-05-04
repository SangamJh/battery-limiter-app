import psutil
import time
import pygame
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import os
import sys
import shutil

# Default settings
high_battery_threshold = 90  # Full charge alert
low_battery_threshold = 15   # Low battery alert
alert_sound = os.path.join(os.path.dirname(__file__),"battery_alert_sound.mp3")    # Default sound file
alerts_enabled = True  # Toggle for alerts
startup_path = os.path.join(os.getenv("APPDATA"), "Microsoft\\Windows\\Start Menu\\Programs\\Startup", "BatteryAlert.exe")

# Function to check Auto-Start status
def is_autostart_enabled():
    return os.path.exists(startup_path)

# Function to play sound
def play_sound():
    if alerts_enabled:
        pygame.mixer.init()
        pygame.mixer.music.load(alert_sound)
        pygame.mixer.music.play()

# Monitor battery in the background
def monitor_battery():
    while True:
        if not alerts_enabled:
            battery_label.config(text="Battery: --%")
            time.sleep(5)
            continue

        battery = psutil.sensors_battery()
        battery_label.config(text=f"Battery: {battery.percent}%")  # Update battery percentage display
        
        if battery.percent >= high_battery_threshold and battery.power_plugged:
            play_sound()
            time.sleep(60)
        elif battery.percent <= low_battery_threshold and not battery.power_plugged:
            play_sound()
            time.sleep(60)
        time.sleep(30)

# Start battery monitoring in a separate thread
def start_monitoring():
    thread = threading.Thread(target=monitor_battery, daemon=True)
    thread.start()

# Function to set custom sound
def select_sound():
    global alert_sound
    file_path = filedialog.askopenfilename(filetypes=[("Audio Files", ".mp3;.wav")])
    if file_path:
        alert_sound = file_path
        sound_label.config(text=f"Sound: {os.path.basename(alert_sound)}")  # Show file name

# Function to set battery percentage thresholds
def set_thresholds():
    global high_battery_threshold, low_battery_threshold
    try:
        high_battery_threshold = int(high_threshold_entry.get())
        low_battery_threshold = int(low_threshold_entry.get())
        messagebox.showinfo("Success", f"Alerts set at {low_battery_threshold}% (low) and {high_battery_threshold}% (high)")
    except ValueError:
        messagebox.showerror("Error", "Enter valid numbers!")

# Function to enable auto-start
def enable_autostart():
    script_path = os.path.abspath(sys.argv[0])
    if not is_autostart_enabled():
        shutil.copy(script_path, startup_path)
        messagebox.showinfo("Success", "Battery Alert will start on boot!")
    update_autostart_status()

# Function to disable auto-start
def disable_autostart():
    if is_autostart_enabled():
        os.remove(startup_path)
        messagebox.showinfo("Success", "Auto-Start disabled!")
    update_autostart_status()

# Function to update auto-start status label
def update_autostart_status():
    auto_start_label.config(text=f"Auto-Start: {'ON' if is_autostart_enabled() else 'OFF'}")

# Function to toggle alerts
def toggle_alerts():
    global alerts_enabled
    alerts_enabled = not alerts_enabled
    status_label.config(text="Alerts: ON" if alerts_enabled else "Alerts: OFF", fg="green" if alerts_enabled else "red")
    toggle_button.config(text="Disable Alerts" if alerts_enabled else "Enable Alerts")

# GUI Setup
root = tk.Tk()
root.title("Battery Alert")

# Battery Percentage Display
battery_label = tk.Label(root, text="Battery: --%")
battery_label.pack()

# Alerts Status Display
status_label = tk.Label(root, text="Alerts: ON", fg="green")
status_label.pack()

# Battery Percentage Settings
tk.Label(root, text="Set Full Charge Alert (%)").pack()
high_threshold_entry = tk.Entry(root)
high_threshold_entry.pack()
high_threshold_entry.insert(0, str(high_battery_threshold))

tk.Label(root, text="Set Low Battery Alert (%)").pack()
low_threshold_entry = tk.Entry(root)
low_threshold_entry.pack()
low_threshold_entry.insert(0, str(low_battery_threshold))

# "Set Alerts" and "Disable Alerts" placed consecutively
buttons_frame = tk.Frame(root)
tk.Button(buttons_frame, text="Set Alerts", command=set_thresholds).pack(side="left", padx=5)
toggle_button = tk.Button(buttons_frame, text="Disable Alerts", command=toggle_alerts)
toggle_button.pack(side="left", padx=5)
buttons_frame.pack()

# Sound selection
tk.Button(root, text="Select Sound", command=select_sound).pack()
sound_label = tk.Label(root, text=f"Sound: {os.path.basename(alert_sound)}")  # Show default sound
sound_label.pack()

# Auto-Start Controls
auto_start_label = tk.Label(root, text=f"Auto-Start: {'ON' if is_autostart_enabled() else 'OFF'}")
auto_start_label.pack()
tk.Button(root, text="Enable Auto-Start", command=enable_autostart).pack()
tk.Button(root, text="Disable Auto-Start", command=disable_autostart).pack()

# Start monitoring & show auto-start status
start_monitoring()
update_autostart_status()

root.mainloop()
