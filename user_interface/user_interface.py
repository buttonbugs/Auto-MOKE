'''
Python Requirement:
Python 3.13

Installation:
pip install tk
pip install numpy
pip install matplotlib
pip install pyvisa
'''

# User Interface
import tkinter
from tkinter import ttk

# Plotting
import numpy as np
import matplotlib.pyplot as plt       # Not Available for Python 3.14.3
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

# File Handling
from pathlib import Path

# Instruments
from instrument_manager import DEFAULT_GPIB_KEPCO, DEFAULT_GPIB_LAKESHORE450, DEFAULT_GPIB_SR830, rm

# Configuration
import config

# Enable Sript
enable_script = False

# Global windows style
regular_font = ("",16)
regular_width = 16
regular_pady = (10,0)

class UserInterface(tkinter.Tk):

    def __init__(self):
        super().__init__()

        self.setup_user_interface()
        self.refresh()

    """
    ------------ Manually Triggered Functions ------------
    These functions are triggered by the user and are not placeholders.
    """

    def refresh(self):

        self.refresh_GPIB_list()
        self.refresh_workfile_list()

    def refresh_GPIB_list(self):

        # Get GPIB list
        GPIB_list = sorted(rm.list_resources())

        # Update list
        self.input_power_supply['values'] = GPIB_list
        self.input_gaussmeter['values'] = GPIB_list
        self.input_lockin_amp['values'] = GPIB_list

        # Update default
        if DEFAULT_GPIB_KEPCO in GPIB_list:
            self.input_power_supply.current(GPIB_list.index(DEFAULT_GPIB_KEPCO))

        if DEFAULT_GPIB_LAKESHORE450 in GPIB_list:
            self.input_gaussmeter.current(GPIB_list.index(DEFAULT_GPIB_LAKESHORE450))

        if DEFAULT_GPIB_SR830 in GPIB_list:
            self.input_lockin_amp.current(GPIB_list.index(DEFAULT_GPIB_SR830))

    def refresh_workfile_list(self):

        # Empty the list
        self.workfile_path_list = []
        workfile_name_list = []

        # Load list from computer
        for workfile_dir in config.workfile_dir:
            workfile_dir = Path(workfile_dir)
            for csv_file_path in workfile_dir.glob("*.csv"):
                self.workfile_path_list.append(csv_file_path)
                workfile_name_list.append(csv_file_path.stem)

        # Update list
        self.input_workfile['values'] = workfile_name_list

        # Set current value
        if len(workfile_name_list) > 0:
            if config.default_workfile_name in workfile_name_list:
                self.input_workfile.current(workfile_name_list.index(config.default_workfile_name))
            else:
                self.input_workfile.current(0)

    def setup_user_interface(self):

        # New window setup
        self.title("Automated MOKE System")
        self.geometry("1920x1000+0+0")          # in case root.state('zoomed') does not work
        self.state('zoomed')                    # Maximize window

        # Configure row to stretch fully vertically
        self.frame_left = tkinter.Frame(self, width=1100)
        self.frame_left.pack(side="left", fill="y", padx=(20, 10), pady=20)
        self.frame_left.pack_propagate(False)

        self.frame_right = tkinter.Frame(self)
        self.frame_right.pack(side="left", fill="both", padx=(10, 20), pady=20, expand=True)

        # ------------ Left Frame ------------

        self.label_file_naming = tkinter.Label(self.frame_left, text="""file naming convention: batch_material1_material2(thickness)_sample#_annealing time and temp_read time(denote r) _wait time(denote w)_step workfile(denote s)_test #
        ie: A687A_Mo_CFB(1.58)_3_10m300C_r1_w2_s.5_#
        if error is writing to power supply open ni max and try communicating with the power supply. if you cannot unplug and replug the blue usb that connects to the gpibs then try again""", justify="left", anchor="w")
        self.label_file_naming.pack(side="top", fill="x")

        self.frame_file = tkinter.Frame(self.frame_left, borderwidth=1, relief=tkinter.SOLID)
        self.frame_file.pack(side="top", fill="x", pady=10)

        for i in range(4):
            self.frame_file.rowconfigure(i, weight=1)

        for i in range(6):
            self.frame_file.columnconfigure(i, weight=1)

        self.label_data_file_name = tkinter.Label(self.frame_file, text="Data file name", anchor="w")
        self.label_data_file_name.grid(row=0, column=0, sticky="nsew", padx=5)
        self.input_data_file_name = tkinter.Entry(self.frame_file)
        self.input_data_file_name.grid(row=1, column=0, columnspan=3, sticky="nsew", padx=5, pady=(0,10))
        self.input_data_file_name.insert(0, "A686K_Mo_CFB(1.46)_5_10m300C_r1_w2_step.01")

        self.label_tester = tkinter.Label(self.frame_file, text="Tester", anchor="w")
        self.label_tester.grid(row=0, column=3, sticky="nsew", padx=5)
        self.input_tester = tkinter.Entry(self.frame_file)
        self.input_tester.grid(row=1, column=3, sticky="nsew", padx=5, pady=(0,10))
        self.input_tester.insert(0, "Mile")

        self.label_power_supply = tkinter.Label(self.frame_file, text="Power supply (6)", anchor="w")
        self.label_power_supply.grid(row=2, column=0, sticky="nsew", padx=5)
        self.input_power_supply = ttk.Combobox(self.frame_file, values=[], state="readonly")      # Setting state="readonly" prevents the user from typing their own custom text
        self.input_power_supply.grid(row=3, column=0, sticky="nsew", padx=5)

        self.label_gaussmeter = tkinter.Label(self.frame_file, text="Gaussmeter (8)", anchor="w")
        self.label_gaussmeter.grid(row=2, column=1, sticky="nsew", padx=5)
        self.input_gaussmeter = ttk.Combobox(self.frame_file, values=[], state="readonly")      # Setting state="readonly" prevents the user from typing their own custom text
        self.input_gaussmeter.grid(row=3, column=1, sticky="nsew", padx=5)

        self.label_lockin_amp = tkinter.Label(self.frame_file, text="Lock in amp (9)", anchor="w")
        self.label_lockin_amp.grid(row=2, column=2, sticky="nsew", padx=5)
        self.input_lockin_amp = ttk.Combobox(self.frame_file, values=[], state="readonly")      # Setting state="readonly" prevents the user from typing their own custom text
        self.input_lockin_amp.grid(row=3, column=2, sticky="nsew", padx=5)

        self.label_wait_time = tkinter.Label(self.frame_file, text="Wait time (ms)", anchor="w")
        self.label_wait_time.grid(row=2, column=3, sticky="nsew", padx=5)
        self.input_wait_time = tkinter.Spinbox(self.frame_file, from_=0, to=9900, increment=100, textvariable=tkinter.IntVar(value=2000))
        self.input_wait_time.grid(row=3, column=3, sticky="nsew", padx=5)

        self.label_average_num = tkinter.Label(self.frame_file, text="# of averaging", anchor="w")
        self.label_average_num.grid(row=2, column=4, sticky="nsew", padx=5)
        self.input_average_num = tkinter.Spinbox(self.frame_file, from_=1, to=1000, increment=1, textvariable=tkinter.IntVar(value=1))
        self.input_average_num.grid(row=3, column=4, sticky="nsew", padx=5)

        self.label_workfile = tkinter.Label(self.frame_file, text="Workfile", anchor="w")
        self.label_workfile.grid(row=2, column=5, sticky="nsew", padx=5)
        self.input_workfile = ttk.Combobox(self.frame_file, values=[], state="readonly")      # Setting state="readonly" prevents the user from typing their own custom text
        self.input_workfile.grid(row=3, column=5, sticky="nsew", padx=5)

        self.label_refresh = tkinter.Label(self.frame_file, text="Refresh GPIB & workfile list", anchor="w")
        self.label_refresh.grid(row=0, column=5, sticky="nsew", padx=5)
        self.input_refresh = tkinter.Button(self.frame_file, text="Refresh", command=self.refresh)
        self.input_refresh.grid(row=1, column=5, sticky="nsew", padx=5)

        self.canvas_main_fig, self.canvas_main_ax = plt.subplots(figsize=(6, 4), dpi=100, layout="constrained")
        self.canvas_main = FigureCanvasTkAgg(self.canvas_main_fig, master=self.frame_left)
        self.update_canvas_main([], [])
        self.canvas_main_toolbar = NavigationToolbar2Tk(self.canvas_main, self.frame_left)
        self.canvas_main_toolbar.update()
        self.canvas_main_wedget = self.canvas_main.get_tk_widget()
        self.canvas_main_wedget.pack(side="top", fill="both", expand=True)

        # ------------ Right Frame ------------

        # Motion Frame
        self.frame_motion = tkinter.Frame(self.frame_right)
        self.frame_motion.pack(side="top", fill="x")

        control_panel_size = 400
        self.frame_motion_control = tkinter.LabelFrame(self.frame_motion, text="Motor Control", width=control_panel_size, height=control_panel_size)
        self.frame_motion_control.grid_propagate(False)
        self.frame_motion_control.pack(side="right", fill="both", expand=False)

        for i in range(3):
            self.frame_motion_control.rowconfigure(i, weight=1)
            self.frame_motion_control.columnconfigure(i, weight=1)

        self.frame_motion_config = tkinter.Frame(self.frame_motion)
        self.frame_motion_config.pack(side="right", fill="both", expand=True)

        # Motion Control
        arrow_button_font = ('TkDefaultFont', 24)
        self.label_motion_coordinate = tkinter.Label(self.frame_motion_control, text="x: 0\ny: 0")
        self.button_motion_control_up = tkinter.Button(self.frame_motion_control, text="y-", font=arrow_button_font, command=lambda: self.move(y=-100, relative=True))
        self.button_motion_control_down = tkinter.Button(self.frame_motion_control, text="y+", font=arrow_button_font, command=lambda: self.move(y=100, relative=True))
        self.button_motion_control_left = tkinter.Button(self.frame_motion_control, text="x+", font=arrow_button_font, command=lambda: self.move(x=100, relative=True))
        self.button_motion_control_right = tkinter.Button(self.frame_motion_control, text="x-", font=arrow_button_font, command=lambda: self.move(x=-100, relative=True))

        self.label_motion_coordinate.grid(row=1, column=1, sticky="nsew")
        self.button_motion_control_up.grid(row=0, column=1, sticky="nsew")
        self.button_motion_control_down.grid(row=2, column=1, sticky="nsew")
        self.button_motion_control_left.grid(row=1, column=0, sticky="nsew")
        self.button_motion_control_right.grid(row=1, column=2, sticky="nsew")

        self.label_random = tkinter.Label(self.frame_motion_config, text="Something " * 5, justify="left", anchor="w")
        self.label_random.pack()

    """
    ------------ Automatically Triggered Functions ------------
    These functions are triggered automatically by the events (not by the user) and are not placeholders.
    """

    # Update labels

    def update_coordinate(self, x: int, y: int):

        self.label_motion_coordinate.config(text=f"x: {x}\ny: {y}")

    # Update canvas

    def update_canvas_main(self, x_values: np.ndarray | list[float], y_values: np.ndarray | list[float], output_file_path: Path | str | None = None):

        self.canvas_main_ax.clear()
        self.canvas_main_ax.plot(x_values, y_values, color="black", marker='s', markerfacecolor='none', linewidth=1)
        self.canvas_main_ax.set_xlabel("Field (kG)")
        self.canvas_main_ax.set_ylabel("X")
        self.canvas_main_ax.grid()
        self.canvas_main_ax.minorticks_on()
        self.canvas_main_ax.grid(which='minor', linestyle=':', linewidth=0.5, color='lightgray')

        if output_file_path:
            self.canvas_main_fig.savefig(output_file_path, dpi=300, transparent=False, bbox_inches='tight')

    """
    ------------ Function Placeholders ------------
    These functions are placeholders and will be replaced by external functions.
    """

    def start(self):
        print("The start button is clicked.")

    def stop(self):
        print("The stop button is clicked.")

    def move(self, *args, **kwargs):
        print("The move button is clicked:", args, kwargs)

if __name__ == "__main__":

    root = UserInterface()
    root.mainloop()