from PySide6.QtCore import QRunnable, Slot, Signal, QObject

from zaberAxes import ZaberAxes
from custom_widgets.projector.Projector import Projector
import time

class WorkerSignals(QObject):
    """
    Defines the signals available from a running worker thread.
    """
    finished = Signal()
    error = Signal(tuple)
    data = Signal(dict)

class AxesWorker(QRunnable):
    """
    Worker thread for getting information from the zaber axes
    """
    def __init__(self, zaberAxes: ZaberAxes):
        super().__init__()
        self.zaberAxes = zaberAxes
        self.running = False
        self.signals = WorkerSignals()

    @Slot()
    def run(self):
        """
        Run method for the worker thread.
        
        This method is executed when the worker thread is started. It continuously emits the positions of the Zaber axes
        using the `data` signal until the `running` flag is set to False. Once the loop is terminated, it emits the `finished`
        signal to indicate that the thread has finished its execution.
        """
        self.running = True
        print("running zthread")
        while self.running:
            if self.zaberAxes.connectionStatus:
                try:
                    self.signals.data.emit(self.zaberAxes.getPositions())
                except RuntimeError as e:
                    self.signals.error.emit(("Runtime Error", f"Could not get positions: {e}"))
                    return
        self.signals.finished.emit()
            

    def stop(self):
        self.running = False

class ProjectorWorker(QRunnable):
    """
    Worker thread for getting information from the projector
    """
    def __init__(self):
        super().__init__()
        self.projector = Projector()
        self.running = False
        self.signals = WorkerSignals()

    @Slot()
    def run(self):
        """
        Run method for the worker thread.

        This method is executed when the worker thread is started. It continuously emits the temperature of the projector
        using the `data` signal until the `running` flag is set to False. Once the loop is terminated, it emits the `finished`
        signal to indicate that the thread has finished its execution.
        """
        self.running = True
        print("running pthread")

        while self.running:
            response, tempData = self.projector.getTemperature()
            self.signals.data.emit(tempData)
            time.sleep(0.5)
            
        self.signals.finished.emit()

    def stop(self):
        self.running = False
