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
import threading

from wakepy import keep     # Prevent the computer from sleeping

class AutoMOKE(UserInterface):

    def __init__(self):

        # Register the UI window
        super().__init__()

        # Intialize devices
        self.command_handler = CommandHandler(callback=self.command_callback)

        # Main loop
        self.mainloop()
        print()

    def command_callback(self, current_x: int, current_y: int):
        self.update_label_coordinate(current_x, current_y)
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

        # Wait time
        wait_time = self.value_wait_time.get() / 1000

        # Register Intruments
        self.power_supply = KepcoPowerSupply(GPIB=self.input_power_supply.get())
        self.gaussmeter = LakeShore450(GPIB=self.input_gaussmeter.get())
        self.lockin_amplifier = SR830(GPIB=self.input_lockin_amp.get())
        self.power_supply.write(0)
        self.power_supply.output(ON)

        # ------------ Outer Iteration ------------
        with keep.presenting():
            for point_index, data_point in enumerate(self.data_points):

                if point_index >= self.input_start_point.current():

                    self.input_start_point.current(point_index)

                    # Move to the data point position
                    self.move(*data_point)

                    # Wait until it reaches the opsition
                    while self.current_position.tolist() != data_point.tolist():
                        time.sleep(0.01)
                        if not self.is_running:
                            return

                    # Let the lock-in amplifier remove the initial noise
                    self.lockin_amplifier.read()
                    time.sleep(wait_time)

                    # ------------ Inner Iteration ------------
                    self.magnetic_field = []
                    self.amp_x = []
                    self.amp_y = []
                    for workfile_data_point in workfile_data:

                        if not self.is_running:
                            return

                        self.power_supply.write(workfile_data_point)
                        time.sleep(wait_time)

                        if not self.is_running:
                            return
                        self.magnetic_field.append(self.gaussmeter.read()[0])
                        
                        if not self.is_running:
                            return
                        self.amp_x.append(self.lockin_amplifier.read(1)[0])
                        
                        if not self.is_running:
                            return
                        self.amp_y.append(self.lockin_amplifier.read(2)[0])

                        self.update_canvas_main()
                        self.update_canvas_amp_y()

                        # TODO: Write data into files
                        # TODO: Calculate switching field and exchange bias

                    if self.value_whether_to_pause.get():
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