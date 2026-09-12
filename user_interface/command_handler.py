'''
Installation:
pip install numpy
pip install pyserial
'''

import time
import serial
import serial.tools.list_ports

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

    def __init__(self, port: str, baudrate: int = 9600, timeout: float | None = None):

        self.serial = serial.Serial(port, baudrate, timeout=timeout)
        time.sleep(2)

