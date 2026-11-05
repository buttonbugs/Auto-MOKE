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
import threading

# Plotting
import numpy as np
import matplotlib.pyplot as plt       # Not Available for Python 3.14.3
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

# File Handling
from pathlib import Path

# Instruments
from instrument_manager import DEFAULT_GPIB_KEPCO, DEFAULT_GPIB_LAKESHORE450, DEFAULT_GPIB_SR830, rm, SR830

# Configuration
import config

# Enable Sript
enable_script = False

# Global windows style
regular_font = ("",16)
regular_width = 16
regular_pady = (10,0)
intial_wafer_x = 1000
intial_wafer_y = 200
vertex_indics = [(0, 0), (0, 1), (1, 1), (1, 0)]

class UserInterface(tkinter.Tk):

    """
    # User Interface

    Usage:

        root = UserInterface()
        root.mainloop()


    """

    def __init__(self):
        super().__init__()

        self.vertices = np.array([
            [intial_wafer_x,    intial_wafer_y],
            [-intial_wafer_x,   intial_wafer_y],
            [-intial_wafer_x,   -intial_wafer_y],
            [intial_wafer_x,    -intial_wafer_y]
        ])

        # Inner data
        self.data_points = np.array([[0,0]], dtype=int)
        self.current_position = np.array([0,0])
        self.amp_x = []
        self.amp_y = []
        self.magnetic_field = []

        # Outer data
        self.switching_field = []
        self.exchange_bias = []

        # Configuration
        self.points_per_row = 10
        self.points_per_column = 1
        self.is_running = False

        self.setup_user_interface()
        self.calculate_data_points()
        self.update_canvas_row()
        self.update_canvas_amp_y()
        self.refresh()

    """
    ------------ Manually Triggered Functions ------------
    These functions are triggered by the user and are not placeholders.
    """

    def set_vertex_to_current(self, i: int, j: int):
        self.value_wafer_edge_x[(i, j)].set(self.current_position[0])
        self.value_wafer_edge_y[(i, j)].set(self.current_position[1])

    def set_vertex_value(self, vertex_index: int):
        if vertex_indics[vertex_index] in self.value_wafer_edge_y:
            self.vertices[vertex_index] = [
                int(self.value_wafer_edge_x[vertex_indics[vertex_index]].get()),
                int(self.value_wafer_edge_y[vertex_indics[vertex_index]].get())
            ]
            self.calculate_data_points()

    def calculate_data_points(self):

        if hasattr(self, "value_points_per_row") and hasattr(self, "value_points_per_column"):
            self.points_per_row = int(self.value_points_per_row.get())
            self.points_per_column = int(self.value_points_per_column.get())

            data_points_2D = np.zeros((self.points_per_column, self.points_per_row, 2), dtype=int)

            top_left = self.vertices[vertex_indics.index((0, 0))]
            top_right = self.vertices[vertex_indics.index((0, 1))]
            bottom_left = self.vertices[vertex_indics.index((1, 0))]
            bottom_right = self.vertices[vertex_indics.index((1, 1))]

            if self.points_per_column > 1:

                left_points = np.linspace(top_left, bottom_left, self.points_per_column)
                right_points = np.linspace(top_right, bottom_right, self.points_per_column)

            else:

                left_points = np.array([(top_left + bottom_left) / 2])
                right_points = np.array([(top_right + bottom_right) / 2])

            for row in range(self.points_per_column):

                if self.points_per_row > 1:
                    data_points_2D[row] = np.linspace(left_points[row], right_points[row], self.points_per_row)

                else:
                    data_points_2D[row] = np.array([(left_points[row] + right_points[row]) / 2])

            self.data_points = data_points_2D.reshape(-1, data_points_2D.shape[2])

        self.update_canvas_position()
        if hasattr(self, "input_start_edge"):
            self.input_start_point['values'] = [f"Point {index}: {tuple(point)}" for index, point in enumerate(self.data_points.tolist())]
            if len(self.input_start_point['values']) > 0:
                self.input_start_point.current(max(0, self.input_start_point.current()))

    def refresh(self):

        self.refresh_time_constant_list()
        self.refresh_GPIB_list()
        self.refresh_workfile_list()

    def refresh_time_constant_list(self):

        self.input_time_constant['values'] = SR830.TIME_CONSTANT_LIST

        # Update default
        if len(SR830.TIME_CONSTANT_LIST) > 0:
            if config.default_time_constant_index < len(SR830.TIME_CONSTANT_LIST):
                self.input_time_constant.current(config.default_time_constant_index)
            else:
                self.input_time_constant.current(len(SR830.TIME_CONSTANT_LIST) - 1)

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
        self.input_data_file_name.insert(0, "A686K_Mo_CFB(1.46)_MokePerp")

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
        self.value_wait_time = tkinter.IntVar(value=2000)
        self.input_wait_time = tkinter.Spinbox(self.frame_file, from_=0, to=9900, increment=100, textvariable=self.value_wait_time)
        self.input_wait_time.grid(row=3, column=3, sticky="nsew", padx=5)

        self.label_time_constant = tkinter.Label(self.frame_file, text="Time constant", anchor="w")
        self.label_time_constant.grid(row=2, column=4, sticky="nsew", padx=5)
        self.input_time_constant = ttk.Combobox(self.frame_file, values=[], state="readonly")      # Setting state="readonly" prevents the user from typing their own custom text
        self.input_time_constant.grid(row=3, column=4, sticky="nsew", padx=5)

        self.label_average_num = tkinter.Label(self.frame_file, text="# of averaging", anchor="w")
        self.label_average_num.grid(row=2, column=5, sticky="nsew", padx=5)
        self.value_average_num = tkinter.IntVar(value=1)
        self.input_average_num = tkinter.Spinbox(self.frame_file, from_=1, to=1000, increment=1, textvariable=self.value_average_num)
        self.input_average_num.grid(row=3, column=5, sticky="nsew", padx=5)

        self.label_workfile = tkinter.Label(self.frame_file, text="Workfile", anchor="w")
        self.label_workfile.grid(row=0, column=4, sticky="nsew", padx=5)
        self.input_workfile = ttk.Combobox(self.frame_file, values=[], state="readonly")      # Setting state="readonly" prevents the user from typing their own custom text
        self.input_workfile.grid(row=1, column=4, sticky="nsew", padx=5, pady=(0,10))

        self.label_refresh = tkinter.Label(self.frame_file, text="Refresh GPIB & workfile list", anchor="w")
        self.label_refresh.grid(row=0, column=5, sticky="nsew", padx=5)
        self.input_refresh = tkinter.Button(self.frame_file, text="Refresh", command=self.refresh)
        self.input_refresh.grid(row=1, column=5, sticky="nsew", padx=5)

        self.canvas_main_fig = Figure(figsize=(6, 4), layout="constrained")     # layout="constrained" removes the margin
        self.canvas_main_ax = self.canvas_main_fig.add_subplot(111)
        self.canvas_main = FigureCanvasTkAgg(self.canvas_main_fig, master=self.frame_left)
        self.update_canvas_main()
        self.canvas_main_toolbar = NavigationToolbar2Tk(self.canvas_main, self.frame_left)
        self.canvas_main_toolbar.update()
        self.canvas_main_wedget = self.canvas_main.get_tk_widget()
        self.canvas_main_wedget.pack(side="top", fill="both", expand=True)

        # ------------ Right Frame ------------

        # Motion Frame
        self.frame_motion = tkinter.Frame(self.frame_right)
        self.frame_motion.pack(side="top", fill="x")

        # Motion Control
        control_panel_size = 400
        self.frame_motion_control = tkinter.LabelFrame(self.frame_motion, text="Motor Control", width=control_panel_size, height=control_panel_size)
        self.frame_motion_control.grid_propagate(False)
        self.frame_motion_control.pack(side="right", fill="both", expand=False)

        for i in range(3):
            self.frame_motion_control.rowconfigure(i, weight=1)
            self.frame_motion_control.columnconfigure(i, weight=1)

        arrow_button_font = ('TkDefaultFont', 24)
        self.label_motion_coordinate = tkinter.Label(self.frame_motion_control, text="x: 0\ny: 0", font=('TkDefaultFont', 16))
        self.button_motion_control_up = tkinter.Button(self.frame_motion_control, text="y-", font=arrow_button_font, command=lambda: self.move(y=-100, relative=True))
        self.button_motion_control_down = tkinter.Button(self.frame_motion_control, text="y+", font=arrow_button_font, command=lambda: self.move(y=100, relative=True))
        self.button_motion_control_left = tkinter.Button(self.frame_motion_control, text="x+", font=arrow_button_font, command=lambda: self.move(x=100, relative=True))
        self.button_motion_control_right = tkinter.Button(self.frame_motion_control, text="x-", font=arrow_button_font, command=lambda: self.move(x=-100, relative=True))

        self.label_motion_coordinate.grid(row=1, column=1, sticky="nsew")
        self.button_motion_control_up.grid(row=0, column=1, sticky="nsew")
        self.button_motion_control_down.grid(row=2, column=1, sticky="nsew")
        self.button_motion_control_left.grid(row=1, column=0, sticky="nsew")
        self.button_motion_control_right.grid(row=1, column=2, sticky="nsew")

        # Iteration Config
        self.frame_iteration_config = tkinter.LabelFrame(self.frame_motion, text="Iteration Configuration")
        self.frame_iteration_config.pack(side="right", fill="both", expand=True)

        for i in range(13):
            self.frame_iteration_config.rowconfigure(i, weight=1)

        self.frame_iteration_config.columnconfigure(0, weight=1)
        self.frame_iteration_config.columnconfigure(1, weight=2)
        self.frame_iteration_config.columnconfigure(2, weight=3)
        self.frame_iteration_config.columnconfigure(3, weight=1)
        self.frame_iteration_config.columnconfigure(4, weight=2)
        self.frame_iteration_config.columnconfigure(5, weight=3)

        self.label_wafer_edge_title = tkinter.Label(self.frame_iteration_config, text="Wafer Corner Positions", justify="left", anchor="w")
        self.label_wafer_edge_title.grid(row=0, column=0, columnspan=6, sticky="nsew")

        self.name_wafer_edge = {}
        self.label_wafer_edge = {}
        self.label_wafer_edge_x = {}
        self.label_wafer_edge_y = {}
        self.input_wafer_edge_x = {}
        self.input_wafer_edge_y = {}
        self.value_wafer_edge_x = {}
        self.value_wafer_edge_y = {}
        self.button_wafer_edge = {}

        for i, vertical_name in enumerate(["Top", "Bottom"]):
            for j, horizona_name in enumerate(["Left", "Right"]):

                vertex_index = vertex_indics.index((i, j))
                self.name_wafer_edge[(i, j)] = (vertical_name, horizona_name)

                self.label_wafer_edge[(i, j)] = tkinter.Label(self.frame_iteration_config, text=f"{vertical_name} {horizona_name}", justify="left", anchor="w")
                self.label_wafer_edge[(i, j)].grid(row=3*i+1, column=3*j, columnspan=3, sticky="nsew")

                self.label_wafer_edge_x[(i, j)] = tkinter.Label(self.frame_iteration_config, text="x", justify="left", anchor="w")
                self.label_wafer_edge_x[(i, j)].grid(row=3*i+2, column=3*j, sticky="ew")
                self.value_wafer_edge_x[(i, j)] = tkinter.IntVar(value=self.vertices[vertex_index][0])
                self.value_wafer_edge_x[(i, j)].trace_add("write", lambda *args, vertex_index = vertex_index: self.set_vertex_value(vertex_index))
                self.input_wafer_edge_x[(i, j)] = tkinter.Spinbox(self.frame_iteration_config, from_=-9999, to=9999, increment=1, textvariable=self.value_wafer_edge_x[(i, j)])
                self.input_wafer_edge_x[(i, j)].grid(row=3*i+2, column=3*j+1, columnspan=2, sticky="ew")

                self.label_wafer_edge_y[(i, j)] = tkinter.Label(self.frame_iteration_config, text="y", justify="left", anchor="w")
                self.label_wafer_edge_y[(i, j)].grid(row=3*i+3, column=3*j, sticky="ew")
                self.value_wafer_edge_y[(i, j)] = tkinter.IntVar(value=self.vertices[vertex_index][1])
                self.value_wafer_edge_y[(i, j)].trace_add("write", lambda *args, vertex_index = vertex_index: self.set_vertex_value(vertex_index))
                self.input_wafer_edge_y[(i, j)] = tkinter.Spinbox(self.frame_iteration_config, from_=-9999, to=9999, increment=1, textvariable=self.value_wafer_edge_y[(i, j)])
                self.input_wafer_edge_y[(i, j)].grid(row=3*i+3, column=3*j+1, columnspan=2, sticky="ew")

                self.button_wafer_edge[(i, j)] = tkinter.Button(self.frame_iteration_config, text="Set to current", command=lambda *args, i=i, j=j: self.set_vertex_to_current(i, j))
                self.button_wafer_edge[(i, j)].grid(row=3*i+1, column=3*j+2, sticky="e")

        self.label_points_per_row = tkinter.Label(self.frame_iteration_config, text="Data Points per Row", anchor="w")
        self.label_points_per_row.grid(row=7, column=0, columnspan=3, sticky="w")
        self.value_points_per_row = tkinter.IntVar(value=10)
        self.value_points_per_row.trace_add("write", lambda *args: self.calculate_data_points())
        self.input_points_per_row = tkinter.Spinbox(self.frame_iteration_config, from_=1, to=500, increment=1, textvariable=self.value_points_per_row)
        self.input_points_per_row.grid(row=7, column=3, columnspan=3, sticky="ew")

        self.label_points_per_column = tkinter.Label(self.frame_iteration_config, text="Data Points per Column", anchor="w")
        self.label_points_per_column.grid(row=8, column=0, columnspan=3, sticky="w")
        self.value_points_per_column = tkinter.IntVar(value=1)
        self.value_points_per_column.trace_add("write", lambda *args: self.calculate_data_points())
        self.input_points_per_column = tkinter.Spinbox(self.frame_iteration_config, from_=1, to=500, increment=1, textvariable=self.value_points_per_column)
        self.input_points_per_column.grid(row=8, column=3, columnspan=3, sticky="ew")

        self.label_start_edge = tkinter.Label(self.frame_iteration_config, text="Starting Position", justify="left", anchor="w")
        self.label_start_edge.grid(row=9, column=0, columnspan=3, sticky="w")
        self.input_start_edge_options = [f"{vertical_name} {horizona_name}" for vertical_name, horizona_name in self.name_wafer_edge.values()]
        self.input_start_edge = ttk.Combobox(self.frame_iteration_config, values=self.input_start_edge_options, state="readonly")      # Setting state="readonly" prevents the user from typing their own custom text
        self.input_start_edge.grid(row=9, column=3, columnspan=3, sticky="ew")
        self.input_start_edge.current(0)
        self.input_start_edge.bind("<<ComboboxSelected>>", lambda *args: self.calculate_data_points())

        self.label_motion_direction = tkinter.Label(self.frame_iteration_config, text="Sweeping Dirction", justify="left", anchor="w")
        self.label_motion_direction.grid(row=10, column=0, columnspan=3, sticky="w")
        self.input_motion_direction_options = ["Horizonal", "Vertical"]
        self.input_motion_direction = ttk.Combobox(self.frame_iteration_config, values=self.input_motion_direction_options, state="readonly")      # Setting state="readonly" prevents the user from typing their own custom text
        self.input_motion_direction.grid(row=10, column=3, columnspan=3, sticky="ew")
        self.input_motion_direction.current(0)
        self.input_motion_direction.bind("<<ComboboxSelected>>", lambda *args: self.calculate_data_points())

        self.label_start_point = tkinter.Label(self.frame_iteration_config, text="Starting Data Point", justify="left", anchor="w")
        self.label_start_point.grid(row=11, column=0, columnspan=3, sticky="w")
        self.input_start_point = ttk.Combobox(self.frame_iteration_config, values=[], state="readonly")      # Setting state="readonly" prevents the user from typing their own custom text
        self.input_start_point.grid(row=11, column=3, columnspan=3, sticky="ew")
        self.input_start_point.bind("<<ComboboxSelected>>", lambda *args: self.calculate_data_points())

        self.label_whether_to_pause = tkinter.Label(self.frame_iteration_config, text="Stop After Each Data Point", justify="left", anchor="w")
        self.label_whether_to_pause.grid(row=12, column=0, columnspan=3, sticky="w")
        self.value_whether_to_pause = tkinter.BooleanVar(value=False)
        self.checkbox_whether_to_pause = tkinter.Checkbutton(self.frame_iteration_config, variable=self.value_whether_to_pause)
        self.checkbox_whether_to_pause.grid(row=12, column=3, columnspan=3, sticky="w")

        # TODO: Add the following entries
        # - Raster scan pattern: 0: unidirectional; 1: bidirectional
        # - Discard edge data points
        # - Clearance, -1 represents not moving to clearance

        # Start / Stop Frame
        self.frame_stop = tkinter.Frame(self.frame_right, width=self.winfo_fpixels('1i') * 2)
        self.frame_stop.pack(side="left", fill="both")
        self.frame_stop.pack_propagate(False)

        stop_button_font = ('TkDefaultFont', 24)
        self.button_start = tkinter.Button(self.frame_stop, text="Start", font=stop_button_font, command=self.start)
        self.button_start.pack(side="top", fill="x")
        self.bind('<Control-r>', lambda *args: self.start())

        self.button_stop = tkinter.Button(self.frame_stop, text="Stop", font=stop_button_font, command=self.stop, fg="red")
        self.button_stop.pack(side="top", fill="x")
        self.bind("<Control-period>", lambda *args: self.stop())

        # Graph Frame
        self.frame_graphs = tkinter.Frame(self.frame_right)
        self.frame_graphs.pack(side="right", fill="both", expand=True)
        self.frame_graphs.grid_propagate(False)

        self.frame_graphs.rowconfigure(0, weight=1)
        self.frame_graphs.rowconfigure(1, weight=1)
        self.frame_graphs.columnconfigure(0, weight=1)

        self.notebook_row_graph = ttk.Notebook(self.frame_graphs)
        self.notebook_row_graph.grid(row=0, column=0, sticky="nsew")

        self.frame_canvas_position = tkinter.Frame(self.notebook_row_graph)
        self.notebook_row_graph.add(self.frame_canvas_position, text="Data Point Positions", compound="center")
        self.canvas_position_fig = Figure(figsize=(6, 4), layout="constrained")     # layout="constrained" removes the margin
        self.canvas_position_ax = self.canvas_position_fig.add_subplot(111)
        self.canvas_position = FigureCanvasTkAgg(self.canvas_position_fig, master=self.frame_canvas_position)
        self.canvas_position_toolbar = NavigationToolbar2Tk(self.canvas_position, self.frame_canvas_position)
        self.canvas_position_toolbar.update()
        self.canvas_position_wedget = self.canvas_position.get_tk_widget()
        self.canvas_position_wedget.pack(side="top", fill="both", expand=True)

        self.frame_canvas_switching = tkinter.Frame(self.notebook_row_graph)
        self.notebook_row_graph.add(self.frame_canvas_switching, text="Switching Field", compound="center")
        self.canvas_switching_fig = Figure(figsize=(6, 4), layout="constrained")     # layout="constrained" removes the margin
        self.canvas_switching_ax = self.canvas_switching_fig.add_subplot(111)
        self.canvas_switching = FigureCanvasTkAgg(self.canvas_switching_fig, master=self.frame_canvas_switching)
        self.canvas_switching_toolbar = NavigationToolbar2Tk(self.canvas_switching, self.frame_canvas_switching)
        self.canvas_switching_toolbar.update()
        self.canvas_switching_wedget = self.canvas_switching.get_tk_widget()
        self.canvas_switching_wedget.pack(side="top", fill="both", expand=True)

        self.frame_canvas_exchange = tkinter.Frame(self.notebook_row_graph)
        self.notebook_row_graph.add(self.frame_canvas_exchange, text="Exchange Bias", compound="center")
        self.canvas_exchange_fig = Figure(figsize=(6, 4), layout="constrained")     # layout="constrained" removes the margin
        self.canvas_exchange_ax = self.canvas_exchange_fig.add_subplot(111)
        self.canvas_exchange = FigureCanvasTkAgg(self.canvas_exchange_fig, master=self.frame_canvas_exchange)
        self.canvas_exchange_toolbar = NavigationToolbar2Tk(self.canvas_exchange, self.frame_canvas_exchange)
        self.canvas_exchange_toolbar.update()
        self.canvas_exchange_wedget = self.canvas_exchange.get_tk_widget()
        self.canvas_exchange_wedget.pack(side="top", fill="both", expand=True)

        self.frame_canvas_amp_y = tkinter.Frame(self.frame_graphs)
        self.frame_canvas_amp_y.grid(row=1, column=0, sticky="nsew")
        self.canvas_amp_y_fig = Figure(figsize=(6, 4), layout="constrained")
        self.canvas_amp_y_ax = self.canvas_amp_y_fig.add_subplot(111)
        self.canvas_amp_y = FigureCanvasTkAgg(self.canvas_amp_y_fig, master=self.frame_canvas_amp_y)
        self.canvas_amp_y_toolbar = NavigationToolbar2Tk(self.canvas_amp_y, self.frame_canvas_amp_y)
        self.canvas_amp_y_toolbar.update()
        self.canvas_amp_y_wedget = self.canvas_amp_y.get_tk_widget()
        self.canvas_amp_y_wedget.pack(side="top", fill="both", expand=True)

    """
    ------------ Automatically Triggered Functions ------------
    These functions are triggered automatically by the events (not by the user) and are not placeholders.
    """

    # Update enable/disable status

    def update_status(self):

        if self.is_running:
            state = tkinter.DISABLED
        else:
            state = tkinter.NORMAL

        # File Frame
        self.input_data_file_name.config(state=state)
        # self.input_tester.config(state=state)
        self.input_power_supply.config(state=state)
        self.input_gaussmeter.config(state=state)
        self.input_lockin_amp.config(state=state)
        self.input_wait_time.config(state=state)
        self.input_time_constant.config(state=state)
        self.input_average_num.config(state=state)
        self.input_workfile.config(state=state)
        self.input_refresh.config(state=state)

        # Motion Control
        self.button_motion_control_up.config(state=state)
        self.button_motion_control_down.config(state=state)
        self.button_motion_control_left.config(state=state)
        self.button_motion_control_right.config(state=state)

        # Iteration Config
        for i, j in self.button_wafer_edge:

            self.input_wafer_edge_x[(i, j)].config(state=state)
            self.input_wafer_edge_y[(i, j)].config(state=state)
            self.button_wafer_edge[(i, j)].config(state=state)

        self.input_points_per_row.config(state=state)
        self.input_points_per_column.config(state=state)
        self.input_start_edge.config(state=state)
        self.input_motion_direction.config(state=state)
        self.input_start_point.config(state=state)

        # Start Button
        self.button_start.config(state=state)

    # Update labels

    def update_label_coordinate(self, x: int, y: int):

        self.label_motion_coordinate.config(text=f"x: {x}\ny: {y}")
        self.current_position[:] = [x, y]

    # Update canvas

    def update_canvas_main(self):

        self.canvas_main_ax.clear()
        self.canvas_main_ax.plot(self.magnetic_field, self.amp_x, color="black", marker='s', markerfacecolor='none', linewidth=1)
        self.canvas_main_ax.set_xlabel("Magnetic Field (kG)")
        self.canvas_main_ax.set_ylabel("In-Phase Voltage $V_x$ (V)")
        self.canvas_main_ax.grid()
        self.canvas_main_ax.minorticks_on()
        self.canvas_main_ax.grid(which='minor', linestyle=':', linewidth=0.5, color='lightgray')

        self.canvas_main.draw()

        return self.canvas_main_ax

    def update_canvas_amp_y(self):
        self.canvas_amp_y_ax.clear()
        self.canvas_amp_y_ax.plot(self.magnetic_field, self.amp_y, color="black", marker='s', markerfacecolor='none', linewidth=1)
        self.canvas_amp_y_ax.set_xlabel("Magnetic Field (kG)")
        self.canvas_amp_y_ax.set_ylabel("Quadrature Voltage  $V_y$ (V)")
        self.canvas_amp_y_ax.grid()
        self.canvas_amp_y_ax.minorticks_on()
        self.canvas_amp_y_ax.grid(which='minor', linestyle=':', linewidth=0.5, color='lightgray')

        self.canvas_amp_y.draw()

        return self.canvas_amp_y_ax

    def update_canvas_position(self):

        self.update_canvas_position_needed = True

        def canvas_position_thread_function():

            self.update_canvas_position_needed = False

            if hasattr(self, "canvas_position_ax"):

                self.canvas_position_ax.clear()
                self.canvas_position_ax.fill(self.vertices[:, 0], self.vertices[:, 1], facecolor='none', edgecolor='black', linewidth=1, label="Wafer")
                self.canvas_position_ax.plot(self.data_points[:, 0], self.data_points[:, 1], color='blue', marker="x", markersize=4, linewidth=0.5, label="Path")
                self.canvas_position_ax.axhline(y=self.current_position[1], color='red', linewidth=0.5)
                self.canvas_position_ax.axvline(x=self.current_position[0], color='red', linewidth=0.5)
                self.canvas_position_ax.scatter([self.current_position[0]], [self.current_position[1]], color='red', label="Current Position", s=16)

                starting_index = self.input_start_point.current()
                if starting_index >=0:
                    # Avoid index out of range
                    starting_position = self.data_points[starting_index]
                    next_position = self.data_points[min(starting_index + 1, len(self.data_points) - 1)]
                    self.canvas_position_ax.arrow(*starting_position, *((next_position - starting_position) / 2), width=1, head_width=40, head_length=40, color='orange', label="Starting Position")

                self.canvas_position_ax.set_xlabel("x")
                self.canvas_position_ax.set_ylabel("y")
                self.canvas_position_ax.invert_xaxis()
                self.canvas_position_ax.legend(ncols=4, loc="lower center", bbox_to_anchor=(0.5, 1.02), frameon=False)
                self.canvas_position_ax.set_aspect('equal')     # Set x:y = 1:1
                

                self.canvas_position.draw()

                if self.update_canvas_position_needed:
                    canvas_position_thread_function()

        if not (hasattr(self, "canvas_position_thread") and self.canvas_position_thread.is_alive()):
            self.canvas_position_thread = threading.Thread(target=canvas_position_thread_function, daemon=True)
            self.canvas_position_thread.start()

    def update_canvas_row(
        self,
        output_file_path: Path | str | None = None
    ):

        # TODO: Draw color map

        num_of_data_point_taken = len(self.switching_field)
        x_values = self.data_points[(self.input_start_point.current() - num_of_data_point_taken + 1) : self.input_start_point.current()+1,0]
        y_values = self.data_points[(self.input_start_point.current() - num_of_data_point_taken + 1) : self.input_start_point.current()+1,1]

        switching_suffix = "_switching_field"
        exchange_suffix = "_exchange_bias"

        self.canvas_switching_ax.clear()
        self.canvas_exchange_ax.clear()
        self.canvas_switching_ax.invert_xaxis()
        self.canvas_exchange_ax.invert_xaxis()

        if self.points_per_column > 1:

            print("Draw color map")

        else:

            self.canvas_switching_ax.scatter(x_values, self.switching_field, color="blue", label="Data Points")
            self.canvas_switching_ax.set_xlabel("Postition")
            self.canvas_switching_ax.set_ylabel("Switching Field (kG)")
            self.canvas_switching_ax.grid()
            self.canvas_switching_ax.minorticks_on()
            self.canvas_switching_ax.grid(which='minor', linestyle=':', linewidth=0.5, color='lightgray')

            self.canvas_switching.draw()

            if output_file_path:
                try:
                    switching_graph_path = output_file_path.with_stem(output_file_path.stem + switching_suffix)
                    self.canvas_switching_fig.savefig(switching_graph_path, dpi=300, transparent=False, bbox_inches='tight')
                except:
                    print("Cannot save the graph (switching). The file might be opened by other apps.")

            self.canvas_exchange_ax.scatter(x_values, self.exchange_bias, color="blue", label="Data Points")
            self.canvas_exchange_ax.set_xlabel("Postition")
            self.canvas_exchange_ax.set_ylabel("Exchange Bias (kG)")
            self.canvas_exchange_ax.grid()
            self.canvas_exchange_ax.minorticks_on()
            self.canvas_exchange_ax.grid(which='minor', linestyle=':', linewidth=0.5, color='lightgray')

            self.canvas_exchange.draw()

            if output_file_path:
                try:
                    exchange_bias_path = output_file_path.with_stem(output_file_path.stem + exchange_suffix)
                    self.canvas_exchange_fig.savefig(exchange_bias_path, dpi=300, transparent=False, bbox_inches='tight')
                except:
                    print("Cannot save the graph (exchange bias). The file might be opened by other apps.")

    """
    ------------ Function Placeholders ------------
    These functions are placeholders and will be replaced by external functions.
    """

    def start(self):
        print("The start button is clicked.")
        self.is_running = True
        self.update_status()

    def stop(self):
        print("The stop button is clicked.")
        self.is_running = False
        self.update_status()

    def move(self, *args, **kwargs):
        print("The move button is clicked:", args, kwargs)

if __name__ == "__main__":

    root = UserInterface()
    root.mainloop()