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

# Instruments
import pyvisa
from instrument_manager import DEFAULT_GPIB_KEPCO, DEFAULT_GPIB_LAKESHORE450

# Enable Sript
enable_script = False

rm = pyvisa.ResourceManager()

class UserInterface(tkinter.Tk):

    def __init__(self):
        super().__init__()

    # Scan device
    def refresh_GPIB_list():

        # Get GPIB list
        GPIB_list = sorted(rm.list_resources())

        # Update list
        input_power_supply['values'] = GPIB_list
        input_gaussmeter['values'] = GPIB_list
        input_amplifier['values'] = GPIB_list

        # Update default
        if DEFAULT_GPIB_KEPCO in GPIB_list:
            input_power_supply.current(GPIB_list.index(DEFAULT_GPIB_KEPCO))

        if DEFAULT_GPIB_LAKESHORE450 in GPIB_list:
            input_gaussmeter.current(GPIB_list.index(DEFAULT_GPIB_LAKESHORE450))

    def refresh_workfile_list():

        input_workfile['values'] = []

""" ------------ User Interface ------------ """

# Global windows style
regular_font = ("",16)
regular_width = 16
regular_pady = (10,0)

# New window setup
root = tkinter.Tk()
root.title("Automated MOKE System")
root.geometry("1920x1000+0+0")          # in case root.state('zoomed') does not work
root.state('zoomed')                    # Maximize window

# Configure row to stretch fully vertically
frame_left = tkinter.Frame(root, width=1200)
frame_left.pack(side="left", fill="y", padx=(20, 10), pady=20)
frame_left.pack_propagate(False)

frame_right = tkinter.Frame(root)
frame_right.pack(side="left", fill="both", padx=(10, 20), pady=20)

# ------------ Left Frame ------------

label_file_naming = tkinter.Label(frame_left, text="""file naming convention: batch_material1_material2(thickness)_sample#_annealing time and temp_read time(denote r) _wait time(denote w)_step workfile(denote s)_test #
ie: A687A_Mo_CFB(1.58)_3_10m300C_r1_w2_s.5_#
if error is writing to power supply open ni max and try communicating with the power supply. if you cannot unplug and replug the blue usb that connects to the gpibs then try again""", justify="left", anchor="w")
label_file_naming.pack(side="top", fill="x")

frame_file = tkinter.Frame(frame_left, borderwidth=1, relief=tkinter.SOLID)
frame_file.pack(side="top", fill="x", pady=10)

frame_file.rowconfigure(0, weight=1)
frame_file.rowconfigure(1, weight=1)
frame_file.rowconfigure(2, weight=1)
frame_file.rowconfigure(3, weight=1)

frame_file.columnconfigure(0, weight=1)
frame_file.columnconfigure(1, weight=1)
frame_file.columnconfigure(2, weight=1)
frame_file.columnconfigure(3, weight=1)
frame_file.columnconfigure(4, weight=1)
frame_file.columnconfigure(5, weight=2)

label_data_file_name = tkinter.Label(frame_file, text="Data file name", anchor="w")
label_data_file_name.grid(row=0, column=0, sticky="nsew", padx=5)
input_data_file_name = tkinter.Entry(frame_file)
input_data_file_name.grid(row=1, column=0, columnspan=3, sticky="nsew", padx=5, pady=(0,10))
input_data_file_name.insert(0, "A687A_Mo_CFB(1.58)_3_10m300C_r1_w2_s.5_1")

label_power_supply = tkinter.Label(frame_file, text="Power supply (6)", anchor="w")
label_power_supply.grid(row=2, column=0, sticky="nsew", padx=5)
input_power_supply = ttk.Combobox(frame_file, values=[], state="readonly")      # Setting state="readonly" prevents the user from typing their own custom text
input_power_supply.grid(row=3, column=0, sticky="nsew", padx=5)

label_gaussmeter = tkinter.Label(frame_file, text="Gaussmeter (8)", anchor="w")
label_gaussmeter.grid(row=2, column=1, sticky="nsew", padx=5)
input_gaussmeter = ttk.Combobox(frame_file, values=[], state="readonly")      # Setting state="readonly" prevents the user from typing their own custom text
input_gaussmeter.grid(row=3, column=1, sticky="nsew", padx=5)

label_amplifier = tkinter.Label(frame_file, text="Lock in amp (9)", anchor="w")
label_amplifier.grid(row=2, column=2, sticky="nsew", padx=5)
input_amplifier = ttk.Combobox(frame_file, values=[], state="readonly")      # Setting state="readonly" prevents the user from typing their own custom text
input_amplifier.grid(row=3, column=2, sticky="nsew", padx=5)

label_wait_time = tkinter.Label(frame_file, text="Wait time (ms)", anchor="w")
label_wait_time.grid(row=2, column=3, sticky="nsew", padx=5)
input_wait_time = tkinter.Spinbox(frame_file, from_=0, to=9900, increment=100, textvariable=tkinter.IntVar(value=2000))
input_wait_time.grid(row=3, column=3, sticky="nsew", padx=5)

label_average_num = tkinter.Label(frame_file, text="# of averaging", anchor="w")
label_average_num.grid(row=2, column=4, sticky="nsew", padx=5)
input_average_num = tkinter.Spinbox(frame_file, from_=1, to=1000, increment=1, textvariable=tkinter.IntVar(value=1))
input_average_num.grid(row=3, column=4, sticky="nsew", padx=5)

label_workfile = tkinter.Label(frame_file, text="Workfile", anchor="w")
label_workfile.grid(row=2, column=5, sticky="nsew", padx=5)
input_workfile = ttk.Combobox(frame_file, values=[], state="readonly")      # Setting state="readonly" prevents the user from typing their own custom text
input_workfile.grid(row=3, column=5, sticky="nsew", padx=5)


# ------------ Right Frame ------------

label_random = tkinter.Label(frame_right, text="Something", justify="left", anchor="w")
label_random.pack()

# Should be run before mainloop but after the UI is defined
refresh_GPIB_list()

root.mainloop()