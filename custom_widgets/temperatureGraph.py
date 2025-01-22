import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure

from PySide6.QtWidgets import QWidget, QApplication

from .temperatureGraph_ui import Ui_TemperatureGraph

class MplCanvas(FigureCanvasQTAgg):
    """
    A custom widget for displaying a Matplotlib figure.

    Inherits from FigureCanvasQTAgg.
    """

    def __init__(self, parent=None, width=5, height=4, dpi=100):
        
        # Create a new figure
        fig = Figure(figsize=(width, height), dpi=dpi, edgecolor='#F0F0F0', )
        fig.patch.set_facecolor('#F0F0F0')
        fig.patch.set_edgecolor('#F0F0F0')

        # Add a subplot
        self.axes = fig.add_subplot(111)

        super(MplCanvas, self).__init__(fig)

class TemperatureGraph(QWidget, Ui_TemperatureGraph):
    """
    A custom widget for displaying temperature data on a graph.

    Inherits from QWidget and Ui_TemperatureGraph.

    Attributes:
        led_temps (list): A list of LED temperatures.
        board_temps (list): A list of board temperatures.
        graph (MplCanvas): An instance of the MplCanvas class for plotting the graph.

    Methods:
        update(self, led_temp:int, board_temp:int): Updates the temperature data and redraws the graph.
    """

    def __init__(self, parent=None):
        """
        Initializes the TemperatureGraph widget.

        Args:
            parent (QWidget): The parent widget. Defaults to None.
        """
        super().__init__(parent)
        self.setupUi(self)

        self._Z = 20
        self.led_temps = [0]*self._Z
        self.board_temps = [0]*self._Z

        self.graph = MplCanvas(self, width=10, height=8, dpi=70)
        self.graph.axes.plot(range(0, self._Z), self.board_temps)

        self.mainLayout.addWidget(self.graph)
        self.show()
    
    def update(self, led_temp:int, board_temp:int):
        """
        Updates the temperature data and redraws the graph.

        Args:
            led_temp (int): The latest LED temperature.
            board_temp (int): The latest board temperature.
        """
        # Update the temps
        self.led_temps.pop(0)
        self.led_temps.append(led_temp)
        self.board_temps.pop(0)
        self.board_temps.append(board_temp)

        self.graph.axes.clear()

        # Set the y axis limits
        self.graph.axes.set_ylim(0, 55)
        self.graph.axes.autoscale(enable=False, axis='both')

        # Set ticks, axes labels, etc.
        self.graph.axes.set_xticks(range(0, self._Z,2))
        self.graph.axes.set_yticks(range(0, 56, 5))
        self.graph.axes.set_ylabel("Temperature (C)")
        self.graph.axes.set_facecolor('white')

        self.graph.axes.plot(range(0, self._Z), self.led_temps, linewidth=0.6, color='red')
        self.graph.axes.plot(range(0, self._Z), self.board_temps, linewidth=0.6, color='blue')
        self.graph.draw()
            