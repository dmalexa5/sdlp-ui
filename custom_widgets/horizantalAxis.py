import sys

from zaber_motion import Units
from zaber_motion.ascii import Connection, Axis, Lockstep

from PySide6.QtWidgets import QWidget, QApplication

try:
    from horizantalAxis_ui import Ui_horizantalAxis
except ImportError:
    from .horizantalAxis_ui import Ui_horizantalAxis

class HorizantalAxis(QWidget, Ui_horizantalAxis):
    """
    A custom widget representing a horizontal axis.

    Args:
        parent (QWidget): The parent widget. Defaults to None.
        axis (Axis): The axis object associated with the widget. Defaults to None.
        label (str): The label for the axis. Defaults to "".

    Attributes:
        posSlider (QSlider): The slider widget for displaying the position of the axis.
        axis (Axis): The axis object associated with the widget.
        label (str): The label for the axis.
        mode (str): The current mode of movement input for the axis.

    """

    def __init__(self, parent=None, axis:Axis=None, label:str=""):
        super().__init__(parent)
        self.setupUi(self)
        self.posSlider.setEnabled(False)
        self.axis = axis
        self.label = label

        # init axis
        self.setupAxes(self.label)

        self.show()

        # Connect button signals
        self.LPushButton.pressed.connect(lambda: self.move(direction=-1))
        self.LPushButton.released.connect(self.released)

        self.RPushButton.pressed.connect(lambda: self.move(direction=1))
        self.RPushButton.released.connect(self.released)

        # Connect combobox signal
        self.mode = 'relative'
        self.comboBox.currentIndexChanged.connect(self.changeMode)
 

    def setupAxes(self, label:str):
        """
        Set up the axis based on its type and label.

        Args:
            label (str): The label for the axis.

        """
        if type(self.axis) == Lockstep:
            max_pos = 300
            min_pos = 0

            
        elif type(self.axis) == Axis:
            max_pos = self.axis.settings.get("limit.max", Units.LENGTH_MILLIMETRES)
            min_pos = self.axis.settings.get("limit.min", Units.LENGTH_MILLIMETRES)
            if self.label == "X Axis":
                print(min_pos, max_pos)
        else:
            self.axisLabel.setText("No axis found")
            self.disable()
            return
        
        self.axisLabel.setText(label)
        self.posSlider.setMaximum(max_pos)
        self.posSlider.setMinimum(min_pos)
        self.posLabel.setText(str(self.axis.get_position(Units.LENGTH_MILLIMETRES)))

    def disable(self):
        """
        Disable the widget.

        """
        self.LPushButton.setEnabled(False)
        self.RPushButton.setEnabled(False)
        self.comboBox.setEnabled(False)
        self.inputLinedit.setEnabled(False)
        self.posSlider.setEnabled(False)
        return

    def move(self, direction:int):
        """
        Move the axis in the specified direction.

        Args:
            direction (int): The direction of movement. -1 for left, 1 for right.

        """
        if not direction**2 == 1:
            print("Invalid direction")
            return

        val = int(self.inputLinedit.text())

        if self.mode == 'speed':
            self.axis.move_velocity(direction*val, Units.VELOCITY_MILLIMETRES_PER_SECOND)
            
        elif self.mode == 'relative':
            self.axis.move_relative(direction*val, Units.LENGTH_MILLIMETRES)
        
        elif self.mode == 'absolute':
            self.axis.move_absolute(direction*val, Units.LENGTH_MILLIMETRES, wait_until_idle=False)
        else:
            print("Invalid mode")
        
        return
    
    def released(self):
        """
        Stop the axis movement.

        """
        if self.mode == 'speed':
            self.axis.stop()
        return
    
    def update(self, pos:int):
        """
        Update the position of the axis.

        Args:
            pos (int): The new position of the axis.

        """
        self.posSlider.setSliderPosition(pos)
        self.posLabel.setText(str(round(pos, 2)))
        return

    def changeMode(self):
        """
        Change the mode of movement for the axis based on the selected option in the combobox.

        """
        if self.comboBox.currentText() == "Move relative (mm)":
            self.mode = 'relative'
        elif self.comboBox.currentText() == "Move absolute (mm)":
            self.mode = 'absolute'
        elif self.comboBox.currentText() == "Move at speed (mm/s)":
            self.mode = 'speed'
        else:
            print("Invalid mode")
        return
    

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # zaber connection
    connection = Connection.open_serial_port("COM7")
    connection.enable_alerts()

    device_list = connection.detect_devices()
    XAxis = device_list[2].get_axis(3)

    widget = HorizantalAxis(axis=XAxis, label="X Axis")
    widget.show()
    sys.exit(app.exec())