import tkinter as tk
from tkinter import ttk, messagebox
import serial
import time
import threading
import serial.tools.list_ports as list_ports
from collections import deque
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Import from hamsa package
from hamsa.hand import (
    curl_thumb, curl_index, curl_middle, curl_ring, curl_pinky, curl_wrist,
    wiggle_thumb, wiggle_index, wiggle_middle, wiggle_ring, wiggle_pinky
)
from hamsa import poses

# Map finger names to control functions
curl_funcs = {
    'thumb': curl_thumb,
    'index': curl_index,
    'middle': curl_middle,
    'ring': curl_ring,
    'pinky': curl_pinky,
    'wrist': curl_wrist
}
wiggle_funcs = {
    'thumb': wiggle_thumb,
    'index': wiggle_index,
    'middle': wiggle_middle,
    'ring': wiggle_ring,
    'pinky': wiggle_pinky
}

# Default positions
DEFAULT_CURL = 100
DEFAULT_WIGGLE = 50
DEFAULT_WRIST = 50

class HandControlUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Nano Hand GUI Controller")
        # ### MODIFIED ### Increased window height
        self.geometry("800x600")
        self.sliders = {}

        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True)

        notebook = ttk.Notebook(main_frame)
        notebook.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        control_frame = ttk.Frame(notebook, padding=10)
        poses_frame = ttk.Frame(notebook, padding=10)

        notebook.add(control_frame, text='Control')
        notebook.add(poses_frame, text='Poses')

        self.create_control_tab(control_frame)
        self.create_poses_tab(poses_frame)
        
        self.initialize_motors()

    def create_control_tab(self, parent_frame):
        """Populates the Control tab with finger sliders."""
        for part in ['thumb', 'index', 'middle', 'ring', 'pinky']:
            self.create_finger_group(parent_frame, part, has_curl=True, has_wiggle=True)
        self.create_finger_group(parent_frame, 'wrist', has_curl=True, has_wiggle=False)

    def create_poses_tab(self, parent_frame):
        """Populates the Poses tab with buttons for each pose."""
        time_frame = ttk.Frame(parent_frame)
        time_frame.pack(pady=(0, 15), anchor='w')
        ttk.Label(time_frame, text="Move Time (ms):").pack(side=tk.LEFT)
        self.move_time_var = tk.StringVar(value="1000")
        ttk.Entry(time_frame, textvariable=self.move_time_var, width=8).pack(side=tk.LEFT, padx=5)
        
        group1_frame = ttk.LabelFrame(parent_frame, text="Poses", padding=10)
        group1_frame.pack(fill=tk.X, expand=True)
        
        group2_frame = ttk.LabelFrame(parent_frame, text="Numbers", padding=10)
        group2_frame.pack(fill=tk.X, expand=True, pady=10)
        
        group1_poses = ['idle', 'pan', 'fist', 'peace', 'ok']
        group2_poses = ['one', 'two', 'three', 'four', 'five', 'six']
        
        for i, pose_name in enumerate(group1_poses):
            pose_func = getattr(poses, pose_name, None)
            if pose_func:
                button = ttk.Button(
                    group1_frame,
                    text=pose_name.title(),
                    command=lambda f=pose_func: self.run_pose_in_thread(f)
                )
                button.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
                group1_frame.columnconfigure(i, weight=1)

        for i, pose_name in enumerate(group2_poses):
            pose_func = getattr(poses, pose_name, None)
            if pose_func:
                button = ttk.Button(
                    group2_frame,
                    text=pose_name.title(),
                    command=lambda f=pose_func: self.run_pose_in_thread(f)
                )
                button.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
                group2_frame.columnconfigure(i, weight=1)


    def run_pose_in_thread(self, pose_func):
        """Executes a pose function in a background thread to keep the GUI responsive."""
        try:
            move_time = int(self.move_time_var.get())
        except ValueError:
            messagebox.showerror("Invalid Time", "Move time must be an integer.")
            return

        thread = threading.Thread(target=pose_func, args=(move_time,), daemon=True)
        thread.start()

    def create_finger_group(self, parent, name, has_curl, has_wiggle):
        """Creates a labeled frame with sliders for a specific part."""
        group = ttk.LabelFrame(parent, text=name.capitalize(), padding=10)
        group.pack(padx=10, pady=5, fill=tk.X)

        # ### MODIFIED ### Use two equally weighted frames to ensure consistent slider lengths
        left_frame = ttk.Frame(group)
        left_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        right_frame = ttk.Frame(group)
        right_frame.pack(side=tk.RIGHT, fill=tk.X, expand=True)

        if has_curl:
            self.create_slider_with_entry(left_frame, name, 'curl')

        if has_wiggle:
            self.create_slider_with_entry(right_frame, name, 'wiggle')

    def create_slider_with_entry(self, parent, name, action):
        """Creates a slider and its entry box for direct input."""
        ttk.Label(parent, text=action.capitalize()).pack(side=tk.LEFT)
        control_var = tk.IntVar()
        slider = ttk.Scale(parent, from_=0, to=100, orient=tk.HORIZONTAL, variable=control_var)
        slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.sliders[(name, action)] = slider
        entry = ttk.Entry(parent, width=5, textvariable=control_var)
        entry.pack(side=tk.LEFT, padx=5)
        
        if action == 'curl':
            if name == 'wrist':
                control_var.set(DEFAULT_WRIST)
            else:
                control_var.set(DEFAULT_CURL)
        elif action == 'wiggle':
            control_var.set(DEFAULT_WIGGLE)

        def on_update(event_val=None):
            try:
                val_int = int(control_var.get())
                if not (0 <= val_int <= 100):
                    val_int = max(0, min(100, val_int))
                    control_var.set(val_int)
                
                position = val_int / 100.0
                move_time = 1000
                if action == 'curl':
                    curl_funcs[name](position, move_time)
                elif action == 'wiggle':
                    wiggle_funcs[name](position, move_time)
            except (ValueError, tk.TclError):
                 messagebox.showerror("Invalid Input", "Please enter a number between 0 and 100.")
                 slider.set(slider.get())

        slider['command'] = on_update
        entry.bind("<Return>", on_update)

    def initialize_motors(self):
        """Sets all motors to their default positions."""
        move_time = 1000
        for finger in ['thumb', 'index', 'middle', 'ring', 'pinky']:
            curl_funcs[finger](DEFAULT_CURL / 100.0, move_time)
            wiggle_funcs[finger](DEFAULT_WIGGLE / 100.0, move_time)
        curl_funcs['wrist'](DEFAULT_WRIST / 100.0, move_time)


if __name__ == "__main__":
    app = HandControlUI()
    app.mainloop()