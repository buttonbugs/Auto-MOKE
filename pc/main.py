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
        print("The start button is clicked.")

    def stop(self):
        print("The stop button is clicked.")

    def move(self, *args, **kwargs):
        self.command_handler.move(*args, **kwargs)

if __name__ == "__main__":

    root = AutoMOKE()