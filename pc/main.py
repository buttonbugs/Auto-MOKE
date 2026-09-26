from user_interface import UserInterface
from command_handler import CommandHandler
from instrument_manager import *

class AutoMOKE(UserInterface):

    def __init__(self):

        # Register the UI window
        super().__init__()

        # Intialize devices
        self.command_handler = CommandHandler(callback=self.command_callback)

        # Main loop
        self.mainloop()

    def command_callback(self, current_x: int, current_y: int):
        print("command_callback():", current_x, current_y)
        self.update_coordinate(current_x, current_y)

    def start(self):
        print("The start button is clicked.")

    def stop(self):
        print("The stop button is clicked.")

    def move(self, *args, **kwargs):
        self.command_handler.move(*args, **kwargs)

if __name__ == "__main__":

    AutoMOKE()