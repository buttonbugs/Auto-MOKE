'''
Python Requirement:
Python 3.13

Installation:
pip install tk
pip install numpy
pip install matplotlib
pip install pyvisa
pip install wakepy
'''

from user_interface import UserInterface
from command_handler import CommandHandler
from instrument_manager import *
from data_analysis import FieldAnalysis
import config

from tkinter import messagebox      # Yes/No message box

import threading
from pathlib import Path
from datetime import datetime
import numpy as np

from wakepy import keep     # Prevent the computer from sleeping

outer_data_file_header = [
    "Postion X (step)",
    "Postion Y (step)",
    "Time",
    "File Name",
    "Tester",
    "Switching Field (Left) (kG)",
    "Switching Field (Right) (kG)",
    "Relative Switching Field (kG)",
    "Exchange Bias (kG)",
    "Field Range (kG)"
]

inner_data_file_header = [
    "Magnetic Field (kG)",
    "Lock-In Amp X (V)",
    "Lock-In Amp Y (V)",
]

class AutoMOKE(UserInterface):

    def __init__(self):

        # Register the UI window
        super().__init__()

        # Intialize devices
        self.command_callback_buffer = (0, 0)
        self.command_callback_buffer_available = False
        self.command_handler = CommandHandler(callback=self.command_callback)

        self.command_callback_checker_thread = threading.Thread(target=self.command_callback_checker, daemon=True)
        self.command_callback_checker_thread.start()

        # Main loop
        self.mainloop()
        print()

    def command_callback(self, current_x: int, current_y: int):
        self.command_callback_buffer = (current_x, current_y)
        self.command_callback_buffer_available = True

    def command_callback_checker(self):

        # Wait for self.mainloop() to be started
        time.sleep(1)

        while True:
            if self.command_callback_buffer_available:
                self.command_callback_buffer_available = False
                self.update_label_coordinate(*self.command_callback_buffer)
                self.update_canvas_position()

    def moke_iteration(self):

        # ------------ Preparation ------------
        # Read Workfile
        workfile_path = self.workfile_path_list[self.input_workfile.current()]
        workfile_data = []
        with open(workfile_path, "r") as workfile:
            workfile_str = workfile.read()
            for workfile_line in workfile_str.split('\n'):
                try:
                    workfile_data.append(float(workfile_line))
                except:
                    pass

        # Data file
        data_file_name = self.input_data_file_name.get()
        data_file_path_list = [(Path(file_dir) / data_file_name).with_suffix(Path(data_file_name).suffix + ".txt") for file_dir in config.data_file_dir]
        graph_file_path_list = [(Path(file_dir) / data_file_name).with_suffix(Path(data_file_name).suffix + ".png") for file_dir in config.graph_file_dir]

        # Check whether the file exists
        for data_file_path in data_file_path_list:

            if data_file_path.exists():

                response = messagebox.askyesno(
                    title="File Exists", 
                    message=f"{data_file_path} already exist. Do you want to replace it?",
                    parent=self
                )

                if response:

                    with open(data_file_path, "w") as data_file:

                        data_file.write("\t".join(outer_data_file_header) + "\n")

                else:

                    self.is_running = False
                    self.stop()
                    return
                

        # Wait time
        wait_time = self.value_wait_time.get() / 1000

        # Register Intruments
        self.lockin_amplifier = SR830(GPIB=self.input_lockin_amp.get())
        self.power_supply = KepcoPowerSupply(GPIB=self.input_power_supply.get())
        self.gaussmeter = LakeShore450(GPIB=self.input_gaussmeter.get())
        self.lockin_amplifier.set_time_constant(self.input_time_constant.current())
        self.power_supply.write(0)
        self.power_supply.output(ON)

        # ------------ Outer Iteration ------------
        with keep.presenting():

            # Clean outer data
            self.switching_field = []
            self.exchange_bias = []
            for point_index, data_point in enumerate(self.data_points):

                if point_index >= self.input_start_point.current():

                    self.input_start_point.current(point_index)

                    # Move to a blocking position
                    blocking_y = np.max(self.vertices.T[1]) + 100
                    self.move(y=blocking_y)

                    # Wait until it reaches the position
                    while self.current_position[1] != blocking_y:
                        time.sleep(0.1)
                        if not self.is_running:
                            return
                        else:
                            self.move(y=blocking_y)

                    # Wait for the lock-in amplifier to refresh
                    time.sleep(wait_time * 2)

                    # Move to the data point position
                    self.move(*data_point)

                    # Wait until it reaches the position
                    while self.current_position.tolist() != data_point.tolist():
                        time.sleep(0.1)
                        if not self.is_running:
                            return
                        else:
                            self.move(*data_point)

                    # Wait for the lock-in amplifier to refresh
                    time.sleep(2)

                    # Let the lock-in amplifier remove the initial noise
                    time.sleep(wait_time)
                    self.lockin_amplifier.read_two()
                    time.sleep(wait_time)

                    # ------------ Inner Iteration ------------
                    # Write file header
                    position_suffix = f"_at_{data_point[0].item()}_{data_point[1].item()}"
                    for data_file_path in data_file_path_list:

                        data_file_path_with_position = data_file_path.with_stem(data_file_path.stem + position_suffix)

                        with open(data_file_path_with_position, "w") as data_file:

                            data_file.write("\t".join(inner_data_file_header) + "\n")

                    # Clean inner data
                    self.magnetic_field = []
                    self.amp_x = []
                    self.amp_y = []
                    for workfile_data_point in workfile_data:

                        # Keep the wafer in place
                        self.move(*data_point)

                        if not self.is_running:
                            return

                        self.power_supply.write(workfile_data_point)

                        if not self.is_running:
                            return

                        # Read lock-in amplifier
                        amp_average_n = self.value_average_num.get()
                        amp_x_results = []
                        amp_y_results = []
                        for i in range(amp_average_n):

                            time.sleep(wait_time)
                            amp_x_result, amp_y_result = self.lockin_amplifier.read_two()[0]

                            amp_x_results.append(amp_x_result)
                            amp_y_results.append(amp_y_result)

                            if not self.is_running:
                                return

                        # Read magnetic field
                        magnetic_field_result = self.gaussmeter.read()[0]
                        self.magnetic_field.append(self.gaussmeter.read()[0])

                        if not self.is_running:
                            return

                        amp_x_result = sum(amp_x_results) / amp_average_n
                        amp_y_result = sum(amp_y_results) / amp_average_n

                        self.amp_x.append(amp_x_result)
                        self.amp_y.append(amp_y_result)

                        self.update_canvas_main()
                        self.update_canvas_amp_y()

                        # TODO: Move self.canvas_main_fig.savefig() to a new thread to prevent blocking the main thread
                        for graph_file_path in graph_file_path_list:

                            graph_file_path_with_position = graph_file_path.with_stem(graph_file_path.stem + position_suffix)
                            try:
                                self.canvas_main_fig.savefig(graph_file_path_with_position, dpi=300, transparent=False, bbox_inches='tight')
                            except:
                                print("Cannot save canvas_main_fig!")

                        # Write data into inner files
                        for data_file_path in data_file_path_list:

                            data_file_path_with_position = data_file_path.with_stem(data_file_path.stem + position_suffix)

                            with open(data_file_path_with_position, "a") as data_file:

                                # Append a new line
                                data_file.write(f"{magnetic_field_result}\t{amp_x_result}\t{amp_y_result}\n")

                    # Calculate switching field and exchange bias
                    field_info = FieldAnalysis(self.magnetic_field, self.amp_x)

                    # Write data into outer files
                    for data_file_path in data_file_path_list:

                        data_file_path_with_position = data_file_path.with_stem(data_file_path.stem + position_suffix)

                        with open(data_file_path, "a") as data_file:

                            data_file.write(f"{data_point[0].item()}\t{data_point[1].item()}\t")
                            data_file.write(datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\t")
                            data_file.write(data_file_path_with_position.name + "\t")
                            data_file.write(self.input_tester.get() + "\t")
                            data_file.write(f"{field_info.switching_field_left.item()}\t")
                            data_file.write(f"{field_info.switching_field_right.item()}\t")
                            data_file.write(f"{field_info.switching_field_relative.item()}\t")
                            data_file.write(f"{field_info.exchange_bias.item()}\t")
                            data_file.write(f"{field_info.field_range.item()}")
                            data_file.write("\n")

                    # Append data to variables
                    self.switching_field.append(field_info.switching_field_relative)
                    self.exchange_bias.append(field_info.exchange_bias)

                    # Plot row graphs and save graphs
                    for graph_file_path in graph_file_path_list:
                        self.update_canvas_row(graph_file_path)

                    if self.value_whether_to_pause.get():

                        # Exit the loop (pause)
                        break

        self.stop()

    def start(self):
        if not self.is_running:
            self.is_running = True
            self.moke_iteration_thread = threading.Thread(target=self.moke_iteration, daemon=True)
            self.moke_iteration_thread.start()
        self.update_status()

    def stop(self):

        if self.is_running:

            # Stop the instruments and disconnect GPIB.
            if hasattr(self, "power_supply"):
                self.power_supply.cleanup()
            if hasattr(self, "gaussmeter"):
                self.gaussmeter.cleanup()
            if hasattr(self, "lockin_amplifier"):
                self.lockin_amplifier.cleanup()

        self.is_running = False
        self.move(0, 0, relative=True)
        self.update_status()

    def move(self, *args, **kwargs):
        self.command_handler.move(*args, **kwargs)

if __name__ == "__main__":

    root = AutoMOKE()