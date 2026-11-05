import pyvisa, time
import atexit                   # For cleanup functions, such as turning off the output, disconnecting to the devices

DEFAULT_TIME_OUT = 5000
DEFAULT_GPIB_KEITHLEY220        = 'GPIB0::22::INSTR'
DEFAULT_GPIB_KEITHLEY2000       = 'GPIB0::16::INSTR'
DEFAULT_GPIB_KEITHLEY2400       = 'GPIB0::24::INSTR'
DEFAULT_GPIB_KEPCO              = 'GPIB0::6::INSTR'
DEFAULT_GPIB_LAKESHORE450       = 'GPIB0::8::INSTR'
DEFAULT_GPIB_PICOSECOND10070A   = 'GPIB0::3::INSTR'
DEFAULT_GPIB_SR830              = 'GPIB0::9::INSTR'

# create a more user-friendly expression
ON = True
OFF = False

rm = pyvisa.ResourceManager()

class Keithley220:
    """
    # Keithley 220 Programmable Current Source

    Args:
        GPIB (str): The GPIB of the instrument (e.g., `GPIB0::22::INSTR`).
        timeout (float): Communication timeout.
        volt_limit (float): Voltage limit.

    Returns:
        Keithley220: The Instrument
    """

    DEFAULT_VOLT_LIMIT = 3

    def __init__(self, GPIB = DEFAULT_GPIB_KEITHLEY220, timeout = DEFAULT_TIME_OUT, volt_limit = DEFAULT_VOLT_LIMIT):
        self.instr = rm.open_resource(GPIB)
        self.instr.timeout = timeout
        self.instr.query('')                        # Check connection
        self.instr.clear()                          # Clear the input and output buffer of the device
        self.instr.write("R0P0F0T4X")               # Mode settingss
        self.set_volt_limit(volt_limit)
        self.write(0)
        atexit.register(self.cleanup)

    def write(self, current: float):
        command = "I{:.3E}X".format(current)
        self.instr.write(command)
        return command
    
    def set_volt_limit(self, volt_limit: float = DEFAULT_VOLT_LIMIT):
        self.instr.write("V{:.3E}X".format(volt_limit))    # Set volt limit

    def output(self, status: bool):
        if status:
            self.instr.write("F1X")
        else:
            self.instr.write("F0X")
    
    def cleanup(self):
        self.output(OFF)
        self.instr.close()      # Close the session (Disconnect the instrument)

class Keithley2000:
    """
    # Keithley 2000 Multimeter

    Args:
        GPIB (str): The GPIB of the instrument (e.g., `GPIB0::16::INSTR`).
        timeout (float): Communication timeout.

    Returns:
        Keithley2000: The Instrument
    """

    def __init__(self, GPIB = DEFAULT_GPIB_KEITHLEY2000, timeout = DEFAULT_TIME_OUT):
        self.instr = rm.open_resource(GPIB)
        self.instr.timeout = timeout
        self.instr.clear()                          # Clear the input and output buffer of the device
        self.instr.write("*RST")                    # Factory reset settings
        self.instr.write("*CLS")                    # Clear status and Error Queue
        time.sleep(0.5)                             # Short pause for the reset to process
        self.instr.write(":FUNC 'VOLT:DC'")         # Configure for DC Voltage
        self.instr.write(":INIT:CONT OFF")          # Stop the continuous free-running mode
        self.instr.write(":TRIG:SOUR IMM")          # Reset the trigger source to 'Immediate' (wait for the bus)
        self.instr.write(":SYST:BEEP:STAT OFF")     # Disable the beeper of the voltmeter, or it will be very noisy
        atexit.register(self.cleanup)

    def read(self, raise_error: bool = False):
        if raise_error:
            voltage_str = self.instr.query(':READ?')
            return float(voltage_str), voltage_str

        # (else)
        try:
            voltage_str = self.instr.query(':READ?')
            return float(voltage_str), voltage_str
        except:
            print("read() Error")
            return 0.0, ''
        
    def cleanup(self):
        self.instr.close()      # Close the session (Disconnect the instrument)

class Keithley2400:
    """
    # Keithley 2400 SourceMeter®

    Please refer to Page 73 in [Keithley 2400 User's Manual](https://download.tek.com/manual/2400S-900-01_K-Sep2011_User.pdf)

    Args:
        GPIB (str): The GPIB of the instrument (e.g., `GPIB0::24::INSTR`).
        timeout (float): Communication timeout.

    Returns:
        Keithley2400: The Instrument
    """

    # `source` and `measure` command code
    CURRENT = "CURR"
    VOLTAGE = "VOLT"
    RESISTANCE = "RES"

    def __init__(self, GPIB = DEFAULT_GPIB_KEITHLEY2400, timeout = DEFAULT_TIME_OUT, source = VOLTAGE, measure = CURRENT):

        # Initialize Instrument
        self.instr = rm.open_resource(GPIB)
        self.instr.timeout = timeout
        self.instr.clear()                          # Clear the input and output buffer of the device
        self.instr.write("*RST")                    # Factory reset settings
        self.instr.write("*CLS")                    # Clear status and Error Queue
        time.sleep(0.5)                             # Short pause for the reset to process

        # Set mode
        self.set_source(source)
        self.set_measure(measure)

        # Other Initialization
        self.instr.write(":TRIG:SOUR IMM")          # Reset the trigger source to 'Immediate' (wait for the bus)
        self.instr.write(":SYST:BEEP:STAT OFF")     # Disable the beeper of the voltmeter, or it will be very noisy
        atexit.register(self.cleanup)

    def set_source(self, source = VOLTAGE):
        self.source = source
        self.instr.write(f':SOUR:FUNC {source}')

    def set_measure(self, measure = CURRENT):
        self.measure = measure
        self.instr.write(f':SENS:FUNC "{measure}"')
        self.instr.write(f':CALC2:FEED {self.measure}')

    def set_relative(self, relative_mode: bool | None = None):
        """
        # Toggle relative mode

        This is equivalent to pressing the `REL` button on the front panel. Its purpose is to null out background offsets or establish a baseline reading. 

        Please refer to Page 159 in [Keithley 2400 User's Manual](https://download.tek.com/manual/2400S-900-01_K-Sep2011_User.pdf)

        Args:
            relative_mode (bool | None): Whether to turn on the relative mode. If it is None, the instrument will automatically take the current input reading and sets it as the REL baseline.

        """

        self.instr.write(f':CALC2:FEED {self.measure}')
        match relative_mode:
            case None:
                # Automatically takes the current input reading and sets it as the REL baseline
                self.instr.write(f":CALC2:NULL:ACQ")

            case True:
                # Turns the Relative function ON
                self.instr.write(f":CALC2:NULL:ACQ")
                self.instr.write(f":CALC2:NULL:STAT ON")

            case False:
                # Turns the Relative function OFF
                self.instr.write(f":CALC2:NULL:STAT OFF")
                self.instr.write(f':CALC2:FEED {self.measure}')

    def output(self, status: bool):
        if status:
            self.instr.write(":OUTP ON")
        else:
            self.instr.write(":OUTP OFF")

    def write(self, value: float):
        self.instr.write(f":SOUR:{self.source} {value:E}")

    def read(self, raise_error: bool = False):

        if raise_error:
            measured_data_str:str = self.instr.query(':READ?')
            measured_data_split = measured_data_str.split(",")
            
            return {
                "voltage":      float(measured_data_split[0]),
                "current":      float(measured_data_split[1]),
                "resistance":   float(measured_data_split[2]),
                "timestamp":    float(measured_data_split[3]),
                "status":       int(float(measured_data_split[4]))
            }, {
                "voltage":      measured_data_split[0],
                "current":      measured_data_split[1],
                "resistance":   measured_data_split[2],
                "timestamp":    measured_data_split[3],
                "status":       measured_data_split[4]
            }

        # (else)
        try:
            measured_data_str:str = self.instr.query(':READ?')
            measured_data_split = measured_data_str.split(",")
            
            return {
                "voltage":      float(measured_data_split[0]),
                "current":      float(measured_data_split[1]),
                "resistance":   float(measured_data_split[2]),
                "timestamp":    float(measured_data_split[3]),
                "status":       int(float(measured_data_split[4]))
            }, {
                "voltage":      measured_data_split[0],
                "current":      measured_data_split[1],
                "resistance":   measured_data_split[2],
                "timestamp":    measured_data_split[3],
                "status":       measured_data_split[4]
            }

        except:
            print("read() Error")
            return {
                "voltage":      0.0,
                "current":      0.0,
                "resistance":   0.0,
                "timestamp":    0.0,
                "status":       0.0
            }, {
                "voltage":      '',
                "current":      '',
                "resistance":   '',
                "timestamp":    '',
                "status":       ''
            }

    def cleanup(self):
        self.output(OFF)
        self.instr.close()      # Close the session (Disconnect the instrument)

class Picosecond10070A:
    """
    # Picosecond Pulse Labs Pulse Generators 10070A

    Args:
        GPIB (str): The GPIB of the instrument (e.g., `GPIB0::3::INSTR`).
        timeout (float): Communication timeout.

    Returns:
        Keithley2000: The Instrument
    """
    amplitude_p = "ha"
    def __init__(self, GPIB = DEFAULT_GPIB_PICOSECOND10070A, timeout = DEFAULT_TIME_OUT):
        self.instr = rm.open_resource(GPIB)
        self.instr.timeout = timeout
        self.instr.clear()                          # Send a device clear
        self.instr.write("*CLS")                    # Clear status registers
        self.instr.read_termination = '\n'
        self.instr.write_termination = '\r\n'       # Try '\n', '\r', or '\r\n'
        atexit.register(self.cleanup)

    def output(self, status: bool):
        if status:
            self.instr.write(":OUTP ON")
        else:
            self.instr.write(":OUTP OFF")

    def write(self, amplitude:float = None, duration:float = None, frequency:float = None, volt_limit:float = None, trigger_level:float = None, trigger_delay:float = None):
        if amplitude:
            self.instr.write(f"AMPL {amplitude:.3E}")

        if duration:
            self.instr.write(f"DUR {duration:.3E}")

        if frequency:
            self.instr.write(f"FREQ {frequency:.3E}")

        if volt_limit:
            self.instr.write(f"LIMIT {volt_limit:.3E}")
            
        if trigger_level:                           # External Trigger Input Level
            self.instr.write(f"LEVEL {trigger_level:.3E}")
            
        if trigger_delay:                           # The timing offset between the trigger event (internal or external) and the actual pulse output
            self.instr.write(f"DEL {trigger_delay:.3E}")

    def cleanup(self):
        self.output(OFF)
        self.instr.close()      # Close the session (Disconnect the instrument)

class KepcoPowerSupply:
    """
    # Kepco Power Supply

    Args:
        GPIB (str): The GPIB of the instrument (e.g., `GPIB0::9::INSTR`).
        timeout (float): Communication timeout.
        current_mode (bool): If `voltage_mode` is true, write voltage value. Otherwise, write current value.
        limit (float): If `voltage_mode` is true, set current limit to `limit`. Otherwise, set voltage limit to `limit`.

    Returns:
        KepcoPowerSupply: The Instrument
    """

    DEFAULT_LIMIT = 10.0

    def __init__(self, GPIB = DEFAULT_GPIB_KEPCO, timeout = DEFAULT_TIME_OUT, voltage_mode = True, limit = DEFAULT_LIMIT):
        self.voltage_mode = voltage_mode
        self.instr = rm.open_resource(GPIB)
        self.instr.timeout = timeout
        self.instr.clear()                          # Clear the input and output buffer of the device
        self.instr.write("*RST")                    # Factory reset settings
        self.instr.write("*CLS")                    # Clear status and Error Queue
        time.sleep(0.5)                             # Short pause for the reset to process

        if voltage_mode:
            self.instr.write("FUNC:MODE VOLT")
        else:
            self.instr.write("FUNC:MODE CURR")

        self.set_limit(limit)
        self.write(0)
        atexit.register(self.cleanup)

    def write(self, value: float):
        if self.voltage_mode:
            self.instr.write(f"VOLT {value:.3E}")
        else:
            self.instr.write(f"CURR {value:.3E}")

    def read(self, raise_error: bool = False, measure: str = None):

        if measure:
            query_str = f"MEAS:{measure}?"

        else:
            if self.voltage_mode:
                query_str = "MEAS:CURR?"
            else:
                query_str = "MEAS:VOLT?"

        if raise_error:
            result_str = self.instr.query(query_str)
            return float(result_str), result_str

        # (else)
        try:
            result_str = self.instr.query(query_str)
            return float(result_str), result_str
        except:
            print("read() Error")
            return 0.0, ''
    
    def set_limit(self, limit: float = DEFAULT_LIMIT):
        
        if self.voltage_mode:
            self.instr.write(f"CURR {limit:.3E}")
        else:
            self.instr.write(f"VOLT {limit:.3E}")

    def output(self, status: bool):
        if status:
            self.instr.write("OUTP ON")
        else:
            self.instr.write("OUTP OFF")

    def cleanup(self):
        self.output(OFF)
        self.instr.close()      # Close the session (Disconnect the instrument)

class LakeShore450:
    """
    Lake Shore 450 Gaussmeter

    Args:
        GPIB (str): The GPIB of the instrument (e.g., `GPIB0::8::INSTR`).
        baud_rate (int): Baud rate of the instrument (300 or 9600, see your front panel setting).

    Returns:
        LakeShore450Gaussmeter: The Instrument
    """

    def __init__(self, GPIB = DEFAULT_GPIB_LAKESHORE450, baud_rate = 300):
        # Open the connection to the Lake Shore 450
        self.instr = rm.open_resource(GPIB)

        # Configure serial communication attributes to match the Lake Shore 450
        self.instr.baud_rate = baud_rate
        self.instr.data_bits = 7
        self.instr.parity = pyvisa.constants.Parity.odd
        self.instr.stop_bits = pyvisa.constants.StopBits.one

        # Crucial for terminating messages correctly
        self.instr.read_termination = '\r\n'
        self.instr.write_termination = '\r\n'

        # Wait
        time.sleep(0.5)

        # Clean up
        atexit.register(self.cleanup)

    def read(self, raise_error: bool = False):
        """ Returns magnetic field in kG """
        if raise_error:
            result_str = self.instr.query('FIELD?')
            return float(result_str), result_str

        # (else)
        try:
            result_str = self.instr.query('FIELD?')
            return float(result_str), result_str
        except:
            print("read() Error")
            return 0.0, ''
        
    def cleanup(self):
        self.instr.close()      # Close the session (Disconnect the instrument)

class SR830:
    """
    # Stanford Research Systems SR830 Dual-Phase DSP Lock-In Amplifier

    Please refer to Page 88 in [SR830 User's Manual](https://www.thinksrs.com/downloads/pdfs/manuals/SR830m.pdf)

    Args:
        GPIB (str): The GPIB of the instrument (e.g., `GPIB0::9::INSTR`).
        timeout (float): Communication timeout.

    Returns:
        SR830: The Instrument
    """

    TIME_CONSTANT_LIST = [
        "10 µs",
        "30 µs",
        "100 µs",
        "300 µs",
        "1 ms",
        "3 ms",
        "10 ms",
        "30 ms",
        "100 ms",
        "300 ms",
        "1 s",
        "3 s",
        "10 s",
        "30 s",
    ]

    def __init__(self, GPIB = DEFAULT_GPIB_SR830, timeout = DEFAULT_TIME_OUT):
        self.instr = rm.open_resource(GPIB)
        self.instr.timeout = timeout
        self.instr.clear()                          # Clear the input and output buffer of the device
        atexit.register(self.cleanup)

    def read(self, measurement: int = 1, raise_error: bool = False):
        """
        Read data from the instrument.

        Args:
            measurement (int): The parameter to be measured.
                Parameters:
                - `1`: Queries the X (in-phase) component
                - `2`: Queries the Y (out-of-phase) component
                - `3`: Queries the R (magnitude/amplitude) component
                - `4`: Queries the θ (phase) component

            raise_error (bool): Whether to raise the error if an error occurs.

        Returns:
            tuple[float, str]: The result.
        """
        if raise_error:
            result = self.instr.query(f'OUTP? {measurement}')
            return float(result), result

        # (else)
        try:
            result = self.instr.query(f'OUTP? {measurement}')
            return float(result), result
        except:
            print("read() Error")
            return 0.0, ''

    def read_two(self, measurement_1: int = 1, measurement_2: int = 2, raise_error: bool = False):
        """
        Read data from the instrument.

        Args:
            measurement_n (int): The parameter to be measured.
                Parameters:
                - `1`: Queries the X (in-phase) component
                - `2`: Queries the Y (out-of-phase) component
                - `3`: Queries the R (magnitude/amplitude) component
                - `4`: Queries the θ (phase) component

            raise_error (bool): Whether to raise the error if an error occurs.

        Returns:
            tuple[tuple[float], str]: The result.
        """
        if raise_error:
            result = self.instr.query(f'SNAP? {measurement_1},{measurement_2}')
            return eval(result), result

        # (else)
        try:
            result = self.instr.query(f'SNAP? {measurement_1},{measurement_2}')
            return eval(result), result
        except:
            print("read() Error")
            return (0.0, 0.0), ''

    def set_time_constant(self, index: int = 10):
        """
        Read data from the instrument.

        Args:
            index (int): The corresponding index of `self.TIME_CONSTANT_LIST`. (e.g., The index 10 represent 1 second).
        """

        self.instr.write(f"OFLT {index}")

    def cleanup(self):
        self.instr.close()      # Close the session (Disconnect the instrument)

if __name__ == "__main__":

    # mykepco = KepcoPowerSupply()
    # mygaussmeter = LakeShore450()
    my_lockin_amp = SR830()

    # time.sleep(1)
    # mykepco.write(5)
    # mykepco.output(ON)
    # time.sleep(1)
    # time.sleep(1)
    # mykepco.write(0)
    # time.sleep(2)

    print(my_lockin_amp.read())