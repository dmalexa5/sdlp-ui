try:
    from Records import Record
except ImportError:
    try:
        from projector.Records import Record
    except ImportError:
        from .Records import Record

import socket
from PySide6.QtCore import Signal, QObject

class ProjectorSignals(QObject):
    '''
    Defines the signals available for a projector.
    '''
    sent = Signal(bytes)
    recordSent = Signal(Record.Record)

class Projector(QObject):
    """
    Represents a projector object that can send commands and data to a client socket.

    Attributes:
        client_socket (socket.socket): The client socket used for communication.
        IP (str): The IP address of the client socket.
        DATA_PORT (int): The port number for sending data.
        IMAGE_DATA_PORT (int): The port number for sending image data.
        signals (ProjectorSignals): The signals object for emitting signals.

    Methods:
        send_record: Sends a record to the client socket and returns the response.
        send: Sends bytes to the client socket.
        start_sequencer: Starts the sequencer.
        stop_sequencer: Stops the sequencer.
        set_reset: Sets the reset state of the sequencer.
        getTemperature: Gets the temperature from the client socket.
        setPower: Sets the power of the LED driver.
        send_image: Sends image packets to the client socket.
        send_sequence: Sends sequence packets to the client socket.
        check_ok: Checks if the response from the client socket is "OK".

        TODO: Add more methods as needed. The projector API is not fully implemented and there is much more functionality avaliable.
        TODO: Implementation of this code should be much more robust and error checking should be added.
    """

    def __init__(self):
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.IP = '192.168.0.10'
        self.DATA_PORT = 52985
        self.IMAGE_DATA_PORT = 52986
        self.signals = ProjectorSignals()
    
    def send_record(self, record: Record.Record) -> str:
        """
        Sends a record to the client socket and returns the response.

        Args:
            record (Record.Record): The record to be sent.

        Returns:
            str: The response received from the client socket specific to the record.
        """
        bytes = record.bytes()
        self.send(bytes)
        self.signals.sent.emit(bytes)  
        response, address = self.client_socket.recvfrom(1024)
        response, status = record.reply(response)
        return response, status

    def send(self, bytes):
        """
        Sends bytes to the client socket.

        Args:
            bytes: The bytes to be sent.
        """
        self.signals.sent.emit(bytes)        
        self.client_socket.sendto(bytes, (self.IP, self.DATA_PORT))

    def start_sequencer(self):
        """
        Starts the sequencer.
        """
        self.send_record(Record.SetSequencerState(2, False))
        self.send_record(Record.SetSequencerState(1, True))

    def stop_sequencer(self):
        """
        Stops the sequencer.
        """
        self.send_record(Record.SetSequencerState(1, False))
    
    def set_reset(self, reset: bool):
        """
        Sets the reset state of the sequencer.

        Args:
            reset (bool): The reset state to be set.
        """
        self.send_record(Record.SetSequencerState(2, reset))
    
    def getTemperature(self):
        """
        Gets the temperature from the client socket.

        Returns:
            Tuple[str, Any]: The response and data received from the client socket.
        """
        response, data = self.send_record(Record.RequestLedTemperature(0))
        return response, data
    
    def setPower(self, power: int):
        """
        Sets the power of the LED driver.

        Args:
            power (int): The power to be set.

        Returns:
            str: The response received from the client socket.
        """
        if power > 4095:
            raise ValueError("Power must be less than 4095. Recommended power is less than 1000")
        elif power < 10:
            raise ValueError("Power must be greater than 10")
        else:
            return self.send_record(Record.SetLedDriverAmplitude(0, power))
    
    def send_image(self, packets, size, width:int=1920):
        """
        Sends image packets to the client socket.

        Args:
            packets: The image packets to be sent.
            size: The size of the image.
            width (int): The width of the image. Default is 1920.

        Returns:
            str: The response received from the client socket.
        """
        # Prepare the projector for image transmission
        self.send_record(Record.SetImageType(4))
        self.send_record(Record.SetInumSize(size))
        self.send_record(Record.ResetSeqNo())
        self.send_record(Record.SetSequencerState(1, False))
        self.send_record(Record.SetSequencerState(2, True))

        # Send the image packets
        for packet in packets:
            self.client_socket.sendto(packet, (self.IP, self.IMAGE_DATA_PORT))

        return self.send_record(Record.SetSequencerState(2, False))

    def send_sequence(self, packets):
        """
        Sends sequence packets to the client socket.

        Args:
            packets: The sequence packets to be sent.
        """
        self.send_record(Record.ResetSeqNo())
        self.send_record(Record.SetSequencerState(1, False))
        self.send_record(Record.SetSequencerState(2, True))

        for packet in packets:
            self.send(packet)
            self.check_ok()
            
        self.send_record(Record.SetSequencerState(2, False))
    
    def check_ok(self):
        """
        Checks if the response from the client socket is "OK".
        Raises an exception if the response is not "OK".
        """
        response, address = self.client_socket.recvfrom(1024)
        if response != Record.OK:
            raise Exception("Error: ", response)
        else:
            print("OK")
        return