from zaber_motion import Units
import Toolbox
from zaberAxes import ZaberAxes

import custom_widgets.projector.Projector as Projector
from PySide6.QtCore import QRunnable, QObject, Signal
import time

# Restricting parameters
#   Currently, the maximum scrolling parameters correspond to the maximum calibrated
#   values for the system. These values are for the 21600 pixel long image at the maximum
#   velocity of 10.18 mm/s with a maximum length of 221.15 mm.
MAX_SIZE = 21600
MAX_VELOCITY = 12 #limitation of projector not the gantry
MAX_LENGTH = 230
X_AXIS_OFFSET = 65
M_AXIS_OFFSET = 380
Y_AXIS_OFFSET = 8
Z_AXIS_OFFSET = 150 #this is the home position or starting position to print
go_up_times = 40 #times to go up after each layer

class PrintSignals(QObject):
    finished = Signal()
    error = Signal(tuple)
    status = Signal(str)


class PrintJob(QRunnable):
    """
    Represents a print job that can be executed in a separate thread.

    Args:
        printInfo (dict): A dictionary containing information about the print job.
            - size (int): The size of the images in the print job.
            - sequence (str): The path to the sequence file for the print job.
            - images (str): The path to the folder containing the images for the print job.
            - velocity (float): The velocity of the printer.
            - distance (float): The distance to scroll the image.

        axes (ZaberAxes): An instance of the ZaberAxes class representing the axes of the printer.

    Attributes:
        printInfo (dict): A dictionary containing information about the print job.
        X (ZaberAxis): The X-axis of the printer.
        Y (ZaberAxis): The Y-axis of the printer.
        Z (ZaberAxis): The Z-axis of the printer.
        M (ZaberAxis): The M-axis of the printer.
        signals (PrintSignals): An instance of the PrintSignals class for emitting signals during the print job.
        projector (Projector): An instance of the Projector class for controlling the projector.

    """

    def __init__(self, printInfo:dict, axes: ZaberAxes):
        super().__init__()
        self.printInfo = printInfo
        self.X = axes.XAxis
        self.Y = axes.YAxis
        self.Z = axes.ZAxis
        self.M = axes.MAxis
        self.signals = PrintSignals()
        self.projector = Projector.Projector()
        self.running = False
        
    
    def stop(self):
        self.projector.stop_sequencer()
        self.running = False

    def setLedAmp(self):
        """
        Sets the power of the LED based on the value entered in the energy_LineEdit.

        Raises:
            ValueError: If the value entered in the energy_LineEdit is not a valid integer.

        Returns:
            None
        """
        energy = self.printInfo["energy"]
        t_exp = self.printInfo["t_exp"]
        intensity = float(energy)/float(t_exp) 
        led_setting = round(77.652*intensity-9.8237)
        print(f'The LED setting is {led_setting}.')
        try:
            power = int(led_setting)
            self.projector.setPower(power)
        except ValueError as e:
            print(f"Error while setting LED: {e}")
        return
    
    def setLedAmp_firstlayer(self):
        times = self.printInfo["times"]
        energy = self.printInfo["energy"]
        t_exp = self.printInfo["t_exp"]
        intensity = float(energy)/t_exp 
        led_setting = times*round(8.0075*intensity-4.1071)
        print(f'The LED setting is {led_setting}.')
        try:
            power = int(led_setting)
            self.projector.setPower(power)
        except ValueError as e:
            print(f"Error while setting LED: {e}")
        return

    def runPrint(self):
        self.running = True
        
        # get the crucial print parameters
        t_exp = self.printInfo["t_exp"] #time exposure of a layer in seconds
        size = self.printInfo["size"]
        # length = self.printInfo["distance"]
        length=(size-1080)*10.8/1000 #converts Scrolling length using no of rows in the image.#5.42
        # velocity = self.printInfo["velocity"] 
        velocity = (((1080*10.8)/1000)/t_exp) #coefficient is multiplied to offset experimental error

        # error check values
        if velocity > MAX_VELOCITY:
            self.signals.error.emit((f"Velocity is too high: {velocity}. Current max: {MAX_VELOCITY}",))
            return
        if length > MAX_LENGTH:
            self.signals.error.emit((f"Length is too high: {length}. Current max: {MAX_LENGTH}",))
            return
        if size > MAX_SIZE:
            self.signals.error.emit((f"Size is too high: {size}. Current max: {MAX_SIZE}",))
            return

        # try:
        #     self.signals.status.emit("Opening sequence file")
        #     sequence_forward = Toolbox.open_sequence(self.printInfo["sequence_forward"])
        #     sequence_backward = Toolbox.open_sequence(self.printInfo["sequence_backward"])
        #     self.signals.status.emit("Successfully opened sequence file. Converting to packets...")
        #     sequencePackets_forward = Toolbox.sequence_to_packets(sequence_forward)
        #     sequencePackets_backward = Toolbox.sequence_to_packets(sequence_backward)
        # except Exception as e:
        #     self.signals.error.emit((f"Error opening sequence file: {e}",))
        #     return
        
        try:
            #self.signals.status.emit("Finished converting sequence to packets. Opening images...")
            print('opening images')
            images = Toolbox.open_images(dir=self.printInfo["images"], size=size)
            self.signals.status.emit("Successfully opened images. Creating image packets...")
            imagePackets = Toolbox.images_to_packets(images)
            self.signals.status.emit("Finished creating image packets.")
        except Exception as e:
            self.signals.error.emit((f"Error opening images: {e}",))
            return
        
        # try:
        #     #self.signals.status.emit("Finished creating image packets. Sending sequence...")
        #     self.projector.send_sequence(sequencePackets)
        #     self.signals.status.emit("Data sent succesfully. Starting print...")
        # except Exception as e:
        #     self.signals.error.emit((f"Error sending sequence: {e}",))
        #     return
        
        try:
            self.M.move_absolute(M_AXIS_OFFSET, Units.LENGTH_MILLIMETRES, velocity=20, velocity_unit=Units.VELOCITY_MILLIMETRES_PER_SECOND, acceleration=20, acceleration_unit=Units.ACCELERATION_MILLIMETRES_PER_SECOND_SQUARED)
            self.X.move_absolute(X_AXIS_OFFSET, Units.LENGTH_MILLIMETRES, velocity=15, velocity_unit=Units.VELOCITY_MILLIMETRES_PER_SECOND)
            self.Z.move_absolute(Z_AXIS_OFFSET, Units.LENGTH_MILLIMETRES, velocity=15, velocity_unit=Units.VELOCITY_MILLIMETRES_PER_SECOND)
            #TODO: Probably, can add BP axis to lower down to touch the resin container.
            #if I want all axis to move at the same time to save some time, I can do this:
            # self.M.move_absolute(M_AXIS_OFFSET, Units.LENGTH_MILLIMETRES, velocity=20, velocity_unit=Units.VELOCITY_MILLIMETRES_PER_SECOND, acceleration=20, acceleration_unit=Units.ACCELERATION_MILLIMETRES_PER_SECOND_SQUARED, wait_until_idle=False)
            # self.X.move_absolute(X_AXIS_OFFSET, Units.LENGTH_MILLIMETRES, velocity=15, velocity_unit=Units.VELOCITY_MILLIMETRES_PER_SECOND, wait_until_idle=False)
            # self.Z.move_absolute(Z_AXIS_OFFSET, Units.LENGTH_MILLIMETRES, velocity=15, velocity_unit=Units.VELOCITY_MILLIMETRES_PER_SECOND)
            # self.M.wait_until_idle()
            # self.X.wait_until_idle()
            # self.Z.wait_until_idle()
        except Exception as e:
            self.signals.error.emit((f"Error moving axes to starting positions axes: {e}",(M_AXIS_OFFSET, X_AXIS_OFFSET)))
            return

        # Print the layers #autocalculates the scrolling distance/lentgh based on no of rows(size) and velocity based on time exposure
        #of a layer and height of fabrication area. 
        self.printLayers(imagePackets, size, length, velocity)

        return
    
    def printLayers(self, imagePackets, size, length, velocity, lateral:bool=False):
        """
        Prints a single layer of the image packets.

        Args:
            imagePackets (list): A list of packets representing the image.
            size (int): The size of the image in no of rows.
            length (float): The length to scroll the projector.
            velocity (int): The velocity to scroll the projector.

        """
        try:
            self.signals.status.emit("Opening sequence file")
            sequence_forward = Toolbox.open_sequence(self.printInfo["sequence_forward"])
            sequence_backward = Toolbox.open_sequence(self.printInfo["sequence_backward"])
            self.signals.status.emit("Successfully opened sequence file. Converting to packets...")
            sequencePackets_forward = Toolbox.sequence_to_packets(sequence_forward)
            sequencePackets_backward = Toolbox.sequence_to_packets(sequence_backward)
        except Exception as e:
            self.signals.error.emit((f"Error opening sequence file: {e}",))
            return
        
        num_layers = len(imagePackets)
        Layer_thickness = self.printInfo["layer_thickness"]
        #This is the loop for printing job

        for idx, packet in enumerate(imagePackets):
            if not self.running:
                return
            
            #if it is first layer, set the LED power using the first layer power setting
            if idx == 0:
                self.setLedAmp_firstlayer()
            else:
                self.setLedAmp()

            try:
                if idx % 2 == 0:
                    self.projector.send_sequence(sequencePackets_forward)
                else:
                    self.projector.send_sequence(sequencePackets_backward)
                self.signals.status.emit("Data sent succesfully. Starting print...")
            except Exception as e:
                self.signals.error.emit((f"Error sending sequence: {e}",))
                return

            self.projector.send_image(packet, size)
            self.signals.status.emit(f"Printing layer {idx+1} out of {num_layers}...")
   
            # Scroll the projector and zaber axes synchronously
            self.projector.start_sequencer()
            if idx %2 == 0:
                self.scroll_for(length, velocity)
            else:
                self.scroll_back(length, velocity)
            self.projector.stop_sequencer()

            # Move the Z-axis to delaminate and to the next layer
            self.Z.move_relative(-go_up_times*Layer_thickness/1000, Units.LENGTH_MILLIMETRES, velocity=0.5, velocity_unit=Units.VELOCITY_MILLIMETRES_PER_SECOND)
            time.sleep(0.5) 
            if idx != num_layers-1:
                self.Z.move_relative((go_up_times - 1)*Layer_thickness/1000, Units.LENGTH_MILLIMETRES, velocity=0.5, velocity_unit=Units.VELOCITY_MILLIMETRES_PER_SECOND)
                time.sleep(0.5) #wait for seconds to material fill in
            
            #if it is last layer, move the z-axis to native home position
            if idx == num_layers-1:
                self.Z.move_absolute(0, Units.LENGTH_MILLIMETRES, velocity=15, velocity_unit=Units.VELOCITY_MILLIMETRES_PER_SECOND)
                #self.X.move_absolute(X_AXIS_OFFSET, Units.LENGTH_MILLIMETRES, velocity=15, velocity_unit=Units.VELOCITY_MILLIMETRES_PER_SECOND)
                return
            
            # TODO: Move to the next strip of the print. This is a placeholder for now- need to determine the correct values
            #       for the X-axis to move to the next strip.
            if lateral:
                STRIP_WIDTH = 30 # mm
                self.X.move_absolute(STRIP_WIDTH, Units.LENGTH_MILLIMETRES, velocity=15, velocity_unit=Units.VELOCITY_MILLIMETRES_PER_SECOND)

        


    def scroll_for(self, length:float, velocity:int):
        """
        Scrolls the Y-axis by the specified length at the given velocity.

        Parameters:
        - length (float): The length to scroll the Y-axis by.
        - velocity (int): The velocity at which to scroll the Y-axis.

        Returns:
        None
        """
        if not self.running:
            return
        self.Y.move_absolute(length + Y_AXIS_OFFSET-0.4, Units.LENGTH_MILLIMETRES, velocity=velocity, velocity_unit=Units.VELOCITY_MILLIMETRES_PER_SECOND)
        #print velocity
        print(f"The current theoretical gantry velocity is: {velocity} mm/s.")

    def scroll_back(self, length:float, velocity:int):
        if not self.running:
            return
        self.Y.move_absolute(0 + Y_AXIS_OFFSET, Units.LENGTH_MILLIMETRES, velocity=velocity, velocity_unit=Units.VELOCITY_MILLIMETRES_PER_SECOND)
        return

    def run(self):
        """
        Executes the runPrint method and emits the 'finished' signal when complete.
        """
        self.runPrint()
        self.signals.finished.emit()
        return
    
