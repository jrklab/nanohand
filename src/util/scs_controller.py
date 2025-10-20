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


# #############################################################################
# ## Constants derived from SCServo.h
# #############################################################################

# Instruction Set
INST_PING = 0x01
INST_READ = 0x02
INST_WRITE = 0x03
INST_REG_WRITE = 0x04
INST_ACTION = 0x05
INST_RESET = 0x06
INST_REBOOT = 0x08
INST_SYNC_WRITE = 0x83

# Register Address Map
REGISTERS = {
    "MODEL_NUMBER": (0, 2, "R"),
    "FIRMWARE_VERSION": (3, 2, "R"),
    "ID": (5, 1, "RW"),
    "BAUD_RATE": (6, 1, "RW"),
    "RETURN_DELAY_TIME": (7, 1, "RW"),
    "RETURN_LEVEL": (8, 1, "RW"),
    "MIN_ANGLE_LIMIT": (9, 2, "RW"),
    "MAX_ANGLE_LIMIT": (11, 2, "RW"),
    "LIMIT_TEMPERATURE": (13, 1, "RW"),
    "MAX_LIMIT_VOLTAGE": (14, 1, "RW"),
    "MIN_LIMIT_VOLTAGE": (15, 1, "RW"),
    "MAX_TORQUE": (16, 2, "RW"),
    "ALARM_LED": (18, 1, "RW"),
    "ALARM_SHUTDOWN": (19, 1, "RW"),
    "COMPLIANCE_P": (21, 1, "RW"),
    "COMPLIANCE_D": (22, 1, "RW"),
    "COMPLIANCE_I": (23, 1, "RW"),
    "PUNCH": (24, 2, "RW"),
    "CW_DEAD_BAND": (26, 1, "RW"),
    "CCW_DEAD_BAND": (27, 1, "RW"),
    "IMAX": (28, 2, "RW"),
    "TORQUE_ENABLE": (40, 1, "RW"),
    "LED": (41, 1, "RW"),
    "GOAL_POSITION": (42, 2, "RW"),
    "GOAL_TIME": (44, 2, "RW"),
    "GOAL_SPEED": (46, 2, "RW"),
    "LOCK": (48, 1, "RW"),
    "PRESENT_POSITION": (56, 2, "R"),
    "PRESENT_SPEED": (58, 2, "R"),
    "PRESENT_LOAD": (60, 2, "R"),
    "PRESENT_VOLTAGE": (62, 1, "R"),
    "PRESENT_TEMPERATURE": (63, 1, "R"),
    "REGISTERED_INSTRUCTION": (64, 1, "R"),
    "ERROR_STATUS": (65, 1, "R"),
    "MOVING": (66, 1, "R"),
    "VIR_POSITION": (67, 2, "R"),
}


# #############################################################################
# ## Protocol Implementation
# #############################################################################

class FeetechProtocol:
    """
    Implements the Feetech SCS servo communication protocol.
    """
    def __init__(self):
        self.ser = None

    def connect(self, port, baudrate):
        try:
            self.ser = serial.Serial(port, baudrate, timeout=0.1)
            return True
        except serial.SerialException as e:
            messagebox.showerror("Connection Error", f"Failed to open port {port}:\n{e}")
            return False

    def disconnect(self):
        if self.ser and self.ser.is_open:
            self.ser.close()
            self.ser = None

    def _calculate_checksum(self, packet_data):
        return ~(sum(packet_data)) & 0xFF

    def _send_packet(self, servo_id, instruction, params=None):
        if not self.ser or not self.ser.is_open:
            return None
        
        params = params or []
        length = len(params) + 2
        packet = [0xFF, 0xFF, servo_id, length, instruction] + params
        checksum = self._calculate_checksum(packet[2:])
        packet.append(checksum)
        
        try:
            self.ser.flushInput()
            self.ser.write(bytearray(packet))
            if instruction == INST_PING:
                self.ser.timeout = 0.025 
            else:
                self.ser.timeout = 0.1
            return self._receive_response()
        except serial.SerialException as e:
            print(f"Serial error during send: {e}")
            return None

    def _receive_response(self):
        header = self.ser.read(2)
        if header != b'\xff\xff':
            return None 

        response_meta = self.ser.read(3)
        if len(response_meta) < 3:
            return None
        
        servo_id, length, error = response_meta
        
        data_and_checksum = self.ser.read(length - 1)
        if not data_and_checksum or len(data_and_checksum) < (length - 1):
            return None
            
        params = data_and_checksum[:-1]
        checksum_received = data_and_checksum[-1]

        checksum_data = [servo_id, length, error] + list(params)
        checksum_calculated = self._calculate_checksum(checksum_data)

        if checksum_calculated == checksum_received:
            return {"id": servo_id, "error": error, "params": params}
        return None

    def ping(self, servo_id):
        response = self._send_packet(servo_id, INST_PING)
        return response is not None and response["id"] == servo_id

    def read_data(self, servo_id, address, length):
            response = self._send_packet(servo_id, INST_READ, [address, length])
            if response and response["error"] == 0 and len(response["params"]) == length:
                if length == 1:
                    return response["params"][0]
                elif length == 2:
                    return (response["params"][0] << 8) | response["params"][1]
            return None

    def write_byte(self, servo_id, address, value):
        response = self._send_packet(servo_id, INST_WRITE, [address, value & 0xFF])
        return response is not None and response["error"] == 0

    def write_word(self, servo_id, address, value):
            low_byte = value & 0xFF
            high_byte = (value >> 8) & 0xFF
            response = self._send_packet(servo_id, INST_WRITE, [address, high_byte, low_byte])
            return response is not None and response["error"] == 0

# #############################################################################
# ## GUI Application
# #############################################################################

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SCS Servo Register Tool")
        self.geometry("1000x800")

        self.feetech = FeetechProtocol()
        self.thread_lock = threading.Lock()
        self.found_ids = []

        self.is_plotting = False
        self.plot_thread = None
        self.plot_update_rate = 10 
        self.plot_window_size = 10
        max_points = self.plot_update_rate * self.plot_window_size
        
        self.plot_data = {
            'time': deque(maxlen=max_points), 'position': deque(maxlen=max_points),
            'torque': deque(maxlen=max_points), 'speed': deque(maxlen=max_points),
            'current': deque(maxlen=max_points), 'voltage': deque(maxlen=max_points),
            'temperature': deque(maxlen=max_points)
        }
        self.start_time = time.time()

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._create_connection_frame()
        self._create_notebook()
        self._create_status_bar()
        self._scan_and_populate_ports()

    def _create_connection_frame(self):
        frame = ttk.LabelFrame(self, text="Connection", padding=10)
        frame.grid(row=0, column=0, padx=10, pady=5, sticky="ew")
        ttk.Label(frame, text="Port:").grid(row=0, column=0, padx=5, sticky="w")
        self.port_var = tk.StringVar()
        self.port_combo = ttk.Combobox(frame, textvariable=self.port_var, width=15, state="readonly")
        self.port_combo.grid(row=0, column=1, padx=5)
        self.scan_ports_btn = ttk.Button(frame, text="🔄", width=3, command=self._scan_and_populate_ports)
        self.scan_ports_btn.grid(row=0, column=2, padx=(0, 10))
        ttk.Label(frame, text="Baud Rate:").grid(row=0, column=3, padx=5, sticky="w")
        self.baud_var = tk.StringVar(value="1000000")
        baud_rates = ["9600", "57600", "115200", "250000", "500000", "1000000"]
        self.baud_combo = ttk.Combobox(frame, textvariable=self.baud_var, values=baud_rates, width=10)
        self.baud_combo.grid(row=0, column=4, padx=5)
        self.connect_btn = ttk.Button(frame, text="Connect", command=self.toggle_connection)
        self.connect_btn.grid(row=0, column=5, padx=10)

    def _scan_and_populate_ports(self):
        ports = [port.device for port in sorted(list_ports.comports())]
        self.port_combo['values'] = ports
        if ports:
            if '/dev/ttyUSB0' in ports: self.port_var.set('/dev/ttyUSB0')
            elif '/dev/ttyUSB1' in ports: self.port_var.set('/dev/ttyUSB1')
            else: self.port_var.set(ports[0])
            self.port_combo.config(state="readonly"); self.connect_btn.config(state="normal")
        else:
            self.port_var.set("No ports found"); self.port_combo.config(state="disabled"); self.connect_btn.config(state="disabled")

    def _create_notebook(self):
        notebook = ttk.Notebook(self)
        notebook.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")
        reg_frame = ttk.Frame(notebook, padding=10)
        notebook.add(reg_frame, text="All Registers")
        self._create_registers_tab(reg_frame)
        debug_frame = ttk.Frame(notebook, padding=10)
        notebook.add(debug_frame, text="Debug")
        self._create_debug_tab(debug_frame)

    def _create_registers_tab(self, parent_frame):
        parent_frame.grid_rowconfigure(0, weight=1); parent_frame.grid_columnconfigure(0, weight=1)
        columns = ("name", "address", "size", "access", "value", "new_value")
        self.tree = ttk.Treeview(parent_frame, columns=columns, show="headings")
        self.tree.heading("name", text="Register Name"); self.tree.heading("address", text="Address (Hex)"); self.tree.heading("size", text="Size (Bytes)"); self.tree.heading("access", text="Access"); self.tree.heading("value", text="Current Value"); self.tree.heading("new_value", text="Value to Write")
        self.tree.column("name", width=150); self.tree.column("address", width=80, anchor="center"); self.tree.column("size", width=80, anchor="center"); self.tree.column("access", width=80, anchor="center"); self.tree.column("value", width=100, anchor="center"); self.tree.column("new_value", width=150, anchor="center")
        for name, (addr, size, access) in sorted(REGISTERS.items(), key=lambda item: item[1][0]): self.tree.insert("", "end", values=(name, f"0x{addr:02X}", size, access, "", ""))
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(parent_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set); scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.bind("<Double-1>", self.on_tree_double_click)
        btn_frame = ttk.Frame(parent_frame); btn_frame.grid(row=1, column=0, columnspan=2, pady=10, sticky="ew")
        ttk.Label(btn_frame, text="Motor ID:").pack(side="left", padx=(0, 5))
        self.id_var = tk.StringVar()
        self.id_combo = ttk.Combobox(btn_frame, textvariable=self.id_var, width=10, state="disabled"); self.id_combo.pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Read Selected", command=lambda: self.read_registers(selected=True)).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Read All", command=lambda: self.read_registers(selected=False)).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Write Selected", command=self.write_selected_register).pack(side="left", padx=5)

    def _create_debug_tab(self, parent_frame):
        parent_frame.grid_rowconfigure(0, weight=1); parent_frame.grid_columnconfigure(0, weight=1)
        main_paned_window = ttk.PanedWindow(parent_frame, orient=tk.VERTICAL)
        main_paned_window.grid(row=0, column=0, sticky="nsew")
        plot_frame = ttk.Frame(main_paned_window)
        controls_base_frame = ttk.Frame(main_paned_window)
        main_paned_window.add(plot_frame, weight=1)
        main_paned_window.add(controls_base_frame, weight=0)
        
        plot_frame.grid_rowconfigure(0, weight=1); plot_frame.grid_columnconfigure(0, weight=1)
        self.fig = plt.Figure(figsize=(5, 4), dpi=100); self.ax1 = self.fig.add_subplot(111); self.ax2 = self.ax1.twinx()
        self.fig.tight_layout(pad=3.0); self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")
        
        checkbox_frame = ttk.Frame(plot_frame); checkbox_frame.grid(row=0, column=1, sticky="nw", padx=10)
        self.plot_vars = {'Position': (tk.BooleanVar(value=True), self.ax1, 'tab:blue'), 'Torque': (tk.BooleanVar(value=True), self.ax2, 'tab:red'), 'Speed': (tk.BooleanVar(value=False), self.ax2, 'tab:green'), 'Current': (tk.BooleanVar(value=False), self.ax2, 'tab:purple'), 'Voltage': (tk.BooleanVar(value=False), self.ax1, 'tab:orange'), 'Temperature': (tk.BooleanVar(value=False), self.ax1, 'tab:brown')}
        for name, (var, _, _) in self.plot_vars.items(): ttk.Checkbutton(checkbox_frame, text=name, variable=var).pack(anchor="w")
        
        servo_control_frame = ttk.LabelFrame(controls_base_frame, text="Servo Control", padding=10)
        servo_control_frame.grid(row=0, column=0, padx=5, pady=5, sticky="ns")
        
        feedback_frame = ttk.LabelFrame(controls_base_frame, text="Servo Feedback", padding=10)
        feedback_frame.grid(row=0, column=1, padx=5, pady=5, sticky="ns")

        self.goal_pos_var = tk.DoubleVar()
        self.goal_pos_slider = ttk.Scale(servo_control_frame, from_=0, to=1023, orient=tk.HORIZONTAL, variable=self.goal_pos_var, command=self._set_goal_pos_from_slider)
        self.goal_pos_slider.grid(row=1, column=0, columnspan=2, sticky="ew", pady=2)
        
        goal_pos_frame = ttk.Frame(servo_control_frame)
        goal_pos_frame.grid(row=0, column=0, columnspan=2, sticky="ew") # ### MODIFIED ### Moved goal entry to top
        ttk.Label(goal_pos_frame, text="Goal Position:").pack(side="left")
        self.goal_pos_entry = ttk.Entry(goal_pos_frame, textvariable=self.goal_pos_var, width=6)
        self.goal_pos_entry.pack(side="left", padx=5)
        self.goal_pos_entry.bind("<Return>", self._set_goal_pos_from_entry)
        
        servo_control_frame.grid_columnconfigure(0, weight=1)
        self.torque_enable_var = tk.BooleanVar(value=True)
        # ### MODIFIED ### Moved torque enable to align with Goal
        ttk.Checkbutton(servo_control_frame, text="Torque Enable", variable=self.torque_enable_var, command=self._set_torque_enable).grid(row=2, column=0, pady=5, sticky='w')
        
        button_frame = ttk.Frame(servo_control_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=5)
        self.start_plot_btn = ttk.Button(button_frame, text="Start Plot", command=self._start_plotting)
        self.start_plot_btn.pack(side="left")
        self.stop_plot_btn = ttk.Button(button_frame, text="Stop Plot", command=self._stop_plotting, state="disabled")
        self.stop_plot_btn.pack(side="left", padx=5)

        self.feedback_vars = {'Voltage': tk.StringVar(value="--"), 'Current': tk.StringVar(value="--"), 'Temperature': tk.StringVar(value="--"), 'Torque': tk.StringVar(value="--"), 'Speed': tk.StringVar(value="--"), 'Position': tk.StringVar(value="--")}
        ttk.Label(feedback_frame, text="Voltage:").grid(row=0, column=0, sticky="w"); ttk.Label(feedback_frame, textvariable=self.feedback_vars['Voltage']).grid(row=0, column=1, sticky="w", padx=2)
        ttk.Label(feedback_frame, text="Current:").grid(row=1, column=0, sticky="w"); ttk.Label(feedback_frame, textvariable=self.feedback_vars['Current']).grid(row=1, column=1, sticky="w", padx=2)
        ttk.Label(feedback_frame, text="Temperature:").grid(row=2, column=0, sticky="w"); ttk.Label(feedback_frame, textvariable=self.feedback_vars['Temperature']).grid(row=2, column=1, sticky="w", padx=2)
        ttk.Label(feedback_frame, text="Torque:").grid(row=3, column=0, sticky="w"); ttk.Label(feedback_frame, textvariable=self.feedback_vars['Torque']).grid(row=3, column=1, sticky="w", padx=2)
        ttk.Label(feedback_frame, text="Speed:").grid(row=4, column=0, sticky="w"); ttk.Label(feedback_frame, textvariable=self.feedback_vars['Speed']).grid(row=4, column=1, sticky="w", padx=2)
        ttk.Label(feedback_frame, text="Position:").grid(row=5, column=0, sticky="w"); ttk.Label(feedback_frame, textvariable=self.feedback_vars['Position']).grid(row=5, column=1, sticky="w", padx=2)


    def on_tree_double_click(self, event):
        region = self.tree.identify_region(event.x, event.y); column_id = self.tree.identify_column(event.x)
        if region != "cell" or column_id != "#6": return
        selected_item = self.tree.focus();
        if not selected_item: return
        x, y, width, height = self.tree.bbox(selected_item, "new_value")
        entry_edit = ttk.Entry(self.tree, style='Treeview'); current_val = self.tree.set(selected_item, "new_value"); entry_edit.insert(0, current_val); entry_edit.select_range(0, 'end'); entry_edit.focus(); entry_edit.place(x=x, y=y, width=width, height=height)
        def on_focus_out(event): self.tree.set(selected_item, "new_value", entry_edit.get()); entry_edit.destroy()
        def on_return(event): on_focus_out(event); self.write_selected_register()
        entry_edit.bind("<FocusOut>", on_focus_out); entry_edit.bind("<Return>", on_return)

    def _create_status_bar(self):
        self.status_var = tk.StringVar(value="Disconnected")
        status_bar = ttk.Label(self, textvariable=self.status_var, anchor="w", relief="sunken")
        status_bar.grid(row=2, column=0, padx=0, pady=0, sticky="ew")

    def toggle_connection(self):
        if self.feetech.ser and self.feetech.ser.is_open:
            if self.is_plotting: self._stop_plotting()
            self.feetech.disconnect(); self.status_var.set("Disconnected"); self.connect_btn.config(text="Connect")
            self.port_combo.config(state="readonly"); self.scan_ports_btn.config(state="normal"); self.baud_combo.config(state="normal")
            self.id_combo['values'] = []; self.id_var.set(""); self.id_combo.config(state="disabled")
        else:
            port = self.port_var.get();
            try:
                baud = int(self.baud_var.get())
                if self.feetech.connect(port, baud):
                    self.status_var.set(f"Connected to {port} at {baud} bps"); self.connect_btn.config(text="Disconnect")
                    self.port_combo.config(state="disabled"); self.scan_ports_btn.config(state="disabled"); self.baud_combo.config(state="disabled")
                    self._execute_in_thread(self._scan_for_servos)
            except ValueError: messagebox.showerror("Invalid Input", "Baud rate must be an integer.")

    def _scan_for_servos(self):
        with self.thread_lock:
            self.after(0, self.status_var.set, "Scanning for servos (0-254)...")
            found = []; [found.append(i) for i in range(255) if self.feetech.ping(i)]
            self.after(0, self._update_id_combobox, found)

    def _update_id_combobox(self, found_ids):
        self.found_ids = found_ids; self.id_combo['values'] = self.found_ids
        if self.found_ids:
            self.id_var.set(self.found_ids[0]); self.id_combo.config(state="readonly")
            self.status_var.set(f"Scan complete. Found {len(self.found_ids)} servo(s).")
            self._set_torque_enable()
        else:
            self.id_combo.config(state="disabled"); self.status_var.set("Scan complete. No servos found on this port.")

    def _execute_in_thread(self, target_func, *args):
        thread = threading.Thread(target=target_func, args=args, daemon=True); thread.start()

    def read_registers(self, selected=False):
        if not (self.feetech.ser and self.feetech.ser.is_open): messagebox.showwarning("Not Connected", "Please connect to a serial port first."); return
        try:
            servo_id_str = self.id_var.get()
            if not servo_id_str: messagebox.showwarning("No Servo Selected", "Please select a servo ID from the dropdown."); return
            servo_id = int(servo_id_str)
        except ValueError: messagebox.showerror("Invalid ID", "Motor ID must be an integer."); return
        items_to_read = self.tree.selection() if selected else self.tree.get_children()
        if not items_to_read and selected: messagebox.showinfo("No Selection", "Please select one or more registers to read."); return
        self.status_var.set(f"Reading registers from ID {servo_id}..."); self._execute_in_thread(self._read_worker, servo_id, items_to_read)

    def _read_worker(self, servo_id, items):
        with self.thread_lock:
            for item in items:
                values = self.tree.item(item, "values"); addr = int(values[1], 16); size = int(values[2])
                result = self.feetech.read_data(servo_id, addr, size)
                if result is not None: self.after(0, self.tree.set, item, "value", str(result))
                else: self.after(0, self.tree.set, item, "value", "Read Fail")
                time.sleep(0.01)
        self.after(0, self.status_var.set, "Read operation complete.")

    def write_selected_register(self):
        if not (self.feetech.ser and self.feetech.ser.is_open): messagebox.showwarning("Not Connected", "Please connect to a serial port first."); return
        selected_items = self.tree.selection()
        if not selected_items: messagebox.showwarning("No Selection", "Please select a register to write."); return
        item = selected_items[0]
        try:
            servo_id_str = self.id_var.get()
            if not servo_id_str: messagebox.showwarning("No Servo Selected", "Please select a servo ID from the dropdown."); return
            servo_id = int(servo_id_str); values = self.tree.item(item, "values"); addr = int(values[1], 16); size = int(values[2]); access = values[3]; new_value_str = self.tree.set(item, "new_value")
            if access == "R": messagebox.showerror("Write Error", f"Register '{values[0]}' is read-only."); return
            if not new_value_str: messagebox.showerror("Invalid Value", "The 'New Value' cell cannot be empty."); return
            new_value = int(new_value_str)
        except ValueError: messagebox.showerror("Invalid Input", "Motor ID and 'New Value' must be integers."); return
        self.status_var.set(f"Writing {new_value} to 0x{addr:02X} on ID {servo_id}..."); self._execute_in_thread(self._write_worker, servo_id, addr, size, new_value, item)

    def _write_worker(self, servo_id, addr, size, value, item):
         with self.thread_lock:
            if size == 1: success = self.feetech.write_byte(servo_id, addr, value)
            else: success = self.feetech.write_word(servo_id, addr, value)
            if success:
                self.after(0, self.status_var.set, f"Write to 0x{addr:02X} successful. Verifying..."); time.sleep(0.02)
                result = self.feetech.read_data(servo_id, addr, size)
                if result is not None: self.after(0, self.tree.set, item, "value", str(result)); self.after(0, self.status_var.set, "Write verified successfully.")
                else: self.after(0, self.status_var.set, "Write sent, but verification failed.")
            else: self.after(0, self.status_var.set, f"Write to 0x{addr:02X} failed.")

    # ### Debug Tab Methods ###
    def _threaded_write_word(self, servo_id, address, value):
        with self.thread_lock:
            self.feetech.write_word(servo_id, address, value)
    
    def _threaded_write_byte(self, servo_id, address, value):
        with self.thread_lock:
            self.feetech.write_byte(servo_id, address, value)

    def _set_goal_pos_from_slider(self, value):
        pos = int(float(value))
        self.goal_pos_var.set(pos)
        self._send_goal_pos_command(pos)
        
    def _set_goal_pos_from_entry(self, event=None):
        try:
            pos = int(self.goal_pos_var.get())
            if not (0 <= pos <= 1023):
                messagebox.showwarning("Out of Range", "Goal position must be between 0 and 1023.")
                self.goal_pos_var.set(max(0, min(1023, pos)))
                return
            self._send_goal_pos_command(pos)
        except ValueError:
            messagebox.showerror("Invalid Input", "Goal position must be an integer.")

    def _send_goal_pos_command(self, pos):
        servo_id_str = self.id_var.get();
        if not servo_id_str or not self.torque_enable_var.get(): return
        servo_id = int(servo_id_str)
        self._execute_in_thread(self._threaded_write_word, servo_id, REGISTERS["GOAL_POSITION"][0], pos)

    def _set_torque_enable(self):
        servo_id_str = self.id_var.get();
        if not servo_id_str: return
        servo_id = int(servo_id_str); enable = 1 if self.torque_enable_var.get() else 0
        self._execute_in_thread(self._threaded_write_byte, servo_id, REGISTERS["TORQUE_ENABLE"][0], enable)

    def _start_plotting(self):
        if not self.feetech.ser or not self.feetech.ser.is_open: messagebox.showwarning("Not Connected", "Please connect to a serial port first."); return
        if not self.id_var.get(): messagebox.showwarning("No Servo Selected", "Please select a servo ID from the dropdown."); return
        if self.is_plotting: return
        self.is_plotting = True; self.start_time = time.time()
        for key in self.plot_data: self.plot_data[key].clear()
        self.plot_thread = threading.Thread(target=self._debug_update_loop, daemon=True); self.plot_thread.start()
        self.start_plot_btn.config(state="disabled"); self.stop_plot_btn.config(state="normal"); self.id_combo.config(state="disabled")

    def _stop_plotting(self):
        self.is_plotting = False
        if self.plot_thread: self.plot_thread.join()
        self.start_plot_btn.config(state="normal"); self.stop_plot_btn.config(state="disabled"); self.id_combo.config(state="readonly")

    def _debug_update_loop(self):
        servo_id = int(self.id_var.get())
        while self.is_plotting:
            with self.thread_lock:
                pos = self.feetech.read_data(servo_id, REGISTERS["PRESENT_POSITION"][0], 2)
                load = self.feetech.read_data(servo_id, REGISTERS["PRESENT_LOAD"][0], 2)
                speed = self.feetech.read_data(servo_id, REGISTERS["PRESENT_SPEED"][0], 2)
                volt = self.feetech.read_data(servo_id, REGISTERS["PRESENT_VOLTAGE"][0], 1)
                temp = self.feetech.read_data(servo_id, REGISTERS["PRESENT_TEMPERATURE"][0], 1)
            
            self.after(0, self.feedback_vars['Position'].set, str(pos) if pos is not None else "--")
            self.after(0, self.feedback_vars['Torque'].set, str(load) if load is not None else "--")
            self.after(0, self.feedback_vars['Speed'].set, str(speed) if speed is not None else "--")
            self.after(0, self.feedback_vars['Voltage'].set, f"{volt/10.0:.1f}" if volt is not None else "--")
            self.after(0, self.feedback_vars['Temperature'].set, str(temp) if temp is not None else "--")
            self.after(0, self.feedback_vars['Current'].set, "--")
            
            if speed is not None and speed > 32767: speed -= 65536
            if load is not None and load > 1023: load -= 1024
            current_time = time.time() - self.start_time
            self.plot_data['time'].append(current_time); self.plot_data['position'].append(pos); self.plot_data['torque'].append(load)
            self.plot_data['speed'].append(speed); self.plot_data['voltage'].append(volt / 10.0 if volt is not None else None)
            self.plot_data['current'].append(None); self.plot_data['temperature'].append(temp)
            
            self.after(0, self._update_plot)
            time.sleep(1.0 / self.plot_update_rate)

    def _update_plot(self):
        if not self.plot_data['time']: return
        self.ax1.clear(); self.ax2.clear()
        lines1, labels1 = [], []; lines2, labels2 = [], []
        for name, (var, ax, color) in self.plot_vars.items():
            if var.get():
                data_key = name.lower()
                if data_key in self.plot_data and len(self.plot_data[data_key]) > 0:
                    line, = ax.plot(self.plot_data['time'], self.plot_data[data_key], color=color, label=name)
                    if ax == self.ax1: lines1.append(line); labels1.append(name)
                    else: lines2.append(line); labels2.append(name)
        self.ax1.set_xlabel("Time (s)"); self.ax1.set_ylabel("Position / Voltage / Temp", color='tab:blue'); self.ax2.set_ylabel("Torque / Speed", color='tab:red')
        current_max_time = self.plot_data['time'][-1]
        self.ax1.set_xlim(max(0, current_max_time - self.plot_window_size), current_max_time + 1)
        if lines1: self.ax1.legend(lines1, labels1, loc='upper left')
        if lines2: self.ax2.legend(lines2, labels2, loc='upper right')
        self.ax1.grid(True); self.fig.tight_layout(pad=3.0); self.canvas.draw()

    def on_closing(self):
        if self.is_plotting: self.is_plotting = False;
        if self.plot_thread: self.plot_thread.join(timeout=0.5)
        self.feetech.disconnect(); self.destroy()

if __name__ == "__main__":
    app = App()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()