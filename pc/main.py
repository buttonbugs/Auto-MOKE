from user_interface import UserInterface
from command_handler import CommandHandler
from instrument_manager import *
import threading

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

    def start(self):
        self.is_running = True
        self.update_status()

    def stop(self):
        self.is_running = False
        self.move(*self.current_position)
        self.update_status()

    def move(self, *args, **kwargs):
        self.command_handler.move(*args, **kwargs)

if __name__ == "__main__":

    root = AutoMOKE()