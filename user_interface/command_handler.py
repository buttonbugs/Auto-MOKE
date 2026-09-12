'''
Installation:
pip install pyserial
'''

import time
import serial
import serial.tools.list_ports
import threading

def get_serial_port_list():
    """
    Return a list of ports

    Returns:

        ports (list[ListPortInfo]): A list of ports with the following attributes
            - port.device
            - port.name
            - port.description
            - port.hwid
            - port.vid
            - port.pid
            - port.serial_number
            - port.location
            - port.manufacturer
            - port.product
            - port.interface
    """
    return serial.tools.list_ports.comports()

class CommandHandler:

    def __init__(self, port: str = None, baudrate: int = 115200, timeout: float = None, callback: function = None):

        self.current_x = 0
        self.current_y = 0

        if port:
            self.serial = serial.Serial(port, baudrate, timeout=timeout)
        else:
            port_list = get_serial_port_list()
            if len(port_list) == 0:
                print("No device is connected.")
                quit()
            self.serial = serial.Serial(port_list[0].name, baudrate, timeout=timeout)

        if callback:
            self.callback = callback

        reading_thread = threading.Thread(target=self.reading_loop, daemon=True)
        reading_thread.start()

    def reading_loop(self):
        while True:
            self.current_x, self.current_y = eval(self.serial.readline())
            self.callback(self.current_x, self.current_y)

    def callback(self, current_x: int, current_y: int):
        print(current_x, current_y)

    def writeline(self, message: str = ""):
        message += "\n"
        self.serial.write(message.encode('utf-8'))

    def move(self, x: int = None, y: int = None, feed: int = None, rapid: bool = True, relative: bool = False):

        # Switch to relative mode
        if relative:
            self.writeline("G91")

        if rapid:
            message = "G0 "
        else:
            message = "G1 "

        if x != None:
            message += f"X{x} "

        if y != None:
            message += f"Y{y} "

        if feed != None:
            message += f"F{feed} "

        self.writeline(message)

        # Switch back to absolute mode
        if relative:
            self.writeline("G90")

    def set_current_position(self, x: int = None, y: int = None):
        message = "G92 "

        if x != None:
            message += f"X{x} "

        if y != None:
            message += f"Y{y} "

        self.writeline(message)

if __name__ == "__main__":

    def my_custom_callback(x,y):
        print("x:", x, "y:", y)

    command_handler = CommandHandler(callback=my_custom_callback)
    # print(command_handler.serial.readline())
    time.sleep(2)
    command_handler.move(100, 100)
    time.sleep(1)
    command_handler.move(100, 100, relative=True)
    time.sleep(1)
    command_handler.move(200, 200, relative=True)
    time.sleep(1)
    command_handler.move(-100, -100, relative=True)
    time.sleep(1)
    command_handler.move(300, 300, relative=True)
    time.sleep(2)
    command_handler.set_current_position(100, 100)
    time.sleep(2)
    command_handler.move(0, 0)
    time.sleep(4)
