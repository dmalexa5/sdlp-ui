import sys
import os

from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtCore import QThreadPool, Slot
from PySide6.QtWidgets import QFileDialog, QMessageBox

from custom_widgets import *
from custom_widgets.horizantalAxis import HorizantalAxis
import custom_widgets.projector.Projector as Projector
import custom_widgets.temperatureGraph as tempGraph

import Toolbox
from runPrint import PrintJob
from zaberAxes import ZaberAxes
from workerThreads import AxesWorker, ProjectorWorker

from mainWindow_ui import Ui_MainWindow
from PIL import Image

class MainWindow(QMainWindow, Ui_MainWindow):
    """
    The main window of the SDLP UI application.

    Inherits from QMainWindow and Ui_MainWindow.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        # initialize the threadpool
        self.threadpool = QThreadPool()
        
        # get the available COM ports
        import serial.tools.list_ports
        ports = serial.tools.list_ports.comports()
        for port in ports:
            self.COMPortComboBox.addItem(port.device)
        self.COMPortComboBox.currentTextChanged.connect(self.addZaberAxes)
        self.addZaberAxes()

        self.projector = Projector.Projector()
        self.addTempGraph() # Add the temperature graph

        self.projectorWorker = ProjectorWorker() # projector worker thread
        self.projectorWorker.signals.data.connect(self.updateTemperature)
        self.projectorWorker.signals.finished.connect(self.finished)
        self.threadpool.start(self.projectorWorker)
        
        # Connect the buttons
        #self.setLedButton.clicked.connect(self.setLedAmp)
        self.runPrintButton.clicked.connect(self.runPrint)
        self.loadImagesButton.clicked.connect(self.loadImages)
        self.t_exp = 1.080001 #edit this time of exposure if you change the scrolling image velocity
    
    def addZaberAxes(self):
        """
        Adds the Zaber axes widgets to the main window.

        Gets the selected COM port from the COMPortComboBox and initializes the ZaberAxes object.
        If the connection to the Zaber axes is successful, creates the HorizantalAxis widgets for each axis
        and adds them to the axisLayout. Starts the axesWorker thread for updating the axes widgets.
        If the connection fails, disables the runPrintButton and clears the axisLayout.
        """
        self.COM = self.COMPortComboBox.currentText()

        self.zaberAxes = ZaberAxes(COMPort=self.COM)
        if self.zaberAxes.connectionStatus == True:
            self.xAxisWidget = HorizantalAxis(self, self.zaberAxes.XAxis, "X Axis")
            self.axisLayout.addWidget(self.xAxisWidget)

            self.yAxisWidget = HorizantalAxis(self, self.zaberAxes.YAxis, "Y Axis")
            self.axisLayout.addWidget(self.yAxisWidget)

            self.zAxisWidget = HorizantalAxis(self, self.zaberAxes.ZAxis, "Z Axis")
            self.axisLayout.addWidget(self.zAxisWidget)

            self.mAxisWidget = HorizantalAxis(self, self.zaberAxes.MAxis, "M Axis")
            self.axisLayout.addWidget(self.mAxisWidget)

            self.axesWorker = AxesWorker(self.zaberAxes) # axes worker thread
            self.axesWorker.signals.data.connect(self.updateAxesWidgets)
            self.axesWorker.signals.finished.connect(self.finished)
            self.threadpool.start(self.axesWorker)
            self.runPrintButton.setEnabled(True)
        else:
            self.runPrintButton.setEnabled(False)
            # clear the axis layout
            for i in reversed(range(self.axisLayout.count())):
                self.axisLayout.itemAt(i).widget().setParent(None)
            # stop the axes worker
            if hasattr(self, "axesWorker"):
                self.axesWorker.stop()


        self.setZaberAxesSettings()
    
    
    def setZaberAxesSettings(self):
        #TODO: set the settings for the zaber axes
        # import json
        # settings = json.load(open("settings.json"))
        return

    @Slot(dict)
    def updateAxesWidgets(self, data):
        """
        Connected to the `data` signal of the `axesWorker` thread. Updates the position and status of each axis widget

        Parameters:
        - data (dict): A dictionary containing the data for each axis. The keys should be "X", "Y", "Z", and "M".

        Returns:
        - None
        """
        self.xAxisWidget.update(data["X"])
        self.yAxisWidget.update(data["Y"])
        self.zAxisWidget.update(data["Z"])
        self.mAxisWidget.update(data["M"])

    @Slot(bytes)
    def updateLog(self, bytes):
        """Write the received bytes to the logTextEdit"""
        self.log(f"Received: {bytes}")
        return

    def addTempGraph(self):
        self.temperatureGraph = tempGraph.TemperatureGraph()
        self.tempGraphLayout.addWidget(self.temperatureGraph)

    @Slot(dict)
    def updateTemperature(self, data):
        """
        Connected to the `data` signal of the `projectorWorker` thread. Updates the temperature labels and the temperature graph.

        Args:
            data (dict): A dictionary containing temperature data.

        Returns:
            None
        """
        self.temperatureGraph.update(data["led_temp"], data["board_temp"])
        self.ledTempLabel.setText(f"LED Temp: {data['led_temp']}")
        self.boardTempLabel.setText(f"Board Temp: {data['board_temp']}")
        self.ledNoLabel.setText(f"LED No: {data['led_no']}")
        self.ledStatusLabel.setText(f"LED Status: {data['read_ok']}")

        # If the log LED checkbox is checked, log the LED data.
        # This is to reduce cluttering in the logs.
        if self.logLedCheckBox.isChecked(): 
            self.logTextEdit.append(f"Received: {data}")

    @Slot()
    def finished(self):
        # TODO: Add any cleanup code here for after the printjob is complete.
        print("Finished")
        return

    def log(self, data):
        self.logTextEdit.append(data)

    # def setLedAmp(self):
    #     """
    #     Sets the power of the LED based on the value entered in the energy_LineEdit.

    #     Raises:
    #         ValueError: If the value entered in the energy_LineEdit is not a valid integer.

    #     Returns:
    #         None
    #     """
    #     energy = int(self.energy_LineEdit.text())
    #     intensity = energy/self.t_exp 
    #     led_setting = round(8.0075*intensity-4.1071)
    #     print(f'The LED setting is {led_setting}.')
    #     try:
    #         power = int(led_setting)
    #         self.projector.setPower(power)
    #     except ValueError as e:
    #         self.log(f"Error: {e}")
    #     return
    
    @Slot()
    def runPrint(self):
        """
        Executes the print job based on the user input.

        If the 'Run Print' button is clicked, it retrieves the necessary input values such as image directory, sequence file,
        velocity, distance, and size. It performs validation checks and displays appropriate error messages if any input is missing.
        If all inputs are valid, it updates the sequence file to match the size of the images, creates a print job worker,
        connects the necessary signals, and starts the print job in a separate thread.

        If the 'Abort Print' button is clicked, it stops the currently running print job and updates the button text.

        Returns:
            None
        """
        # TODO: It is recommended to add more validation checks for the input values.
        # TODO: Add a confirmation dialog before starting or cancelling the print job.
        # TODO: Update the progress bar to show the progress of the print job.
        # TODO: Add a status label to show the current status of the print job.
        # TODO: Separate the print job logic and abort code into separate functions for better organization.

        if self.runPrintButton.text() == "Run Print":

            #first change the LED setting as per the input energy
            #self.setLedAmp()
            imgDir = self.imageDirLineEdit.text()
            seqFile = self.seqFileComboBox.currentText()
            energy = self.energy_LineEdit.text()
            times = int(self.times_LineEdit.text())
            layer_thickness = int(self.layerthickness_LineEdit.text())
            #velocity = self.velocityLineEdit.text()
            t_exp = self.t_exp
            #distance = self.distanceLineEdit.text()
            #size = self.sizeLineEdit.text()
            #find the first image to auto detect the size of the images
            image_files = [f for f in os.listdir(imgDir) if os.path.isfile(os.path.join(imgDir, f))]
            image_width, image_height = Image.open(os.path.join(imgDir,image_files[1])).size
            size = image_height
            residual = int((1440-int(size)%1440))
            size = int(size)+int(2*1440)+residual #add the 2*1080 to account for the black borders
            if imgDir == "":
                self.log("No directory selected")
                return
            elif seqFile != "default":
                seqFile = QFileDialog.getOpenFileName(self, "Select Sequence File", filter="Text Files (*.txt)")
                return
            elif size == "": #distance == "" or velocity == "" or
                self.log("Missing print information (velocity, distance, size must be filled)")
                return
            else:
                size = int(size);  t_exp = float(t_exp); # distance = float(distance) ;velocity = float(velocity);
                seqFile_forward = r"multi-image-scroll-seq-forward.txt"
                seqFile_backward = r"multi-image-scroll-seq-backward.txt"
                try:
                    Toolbox.update_size_in_seq(seqFile_forward, size, t_exp) # Automatically updates the sequence file to match the size of the images
                    Toolbox.update_size_in_seq(seqFile_backward, size, t_exp)
                except Exception as e:
                    base_path = os.path.join("SDLP_UI")
                    seqFile_forward = os.path.join(base_path, seqFile_forward)
                    seqFile_backward = os.path.join(base_path, seqFile_backward)
                    Toolbox.update_size_in_seq(seqFile_forward, size, t_exp)
                    Toolbox.update_size_in_seq(seqFile_backward, size, t_exp)
                finally:
                    printInfo = {
                        "size": size,
                        "energy" : energy,
                        "t_exp": t_exp,
                        "sequence_forward": seqFile_forward,
                        "sequence_backward": seqFile_backward,
                        "times":times,
                        "layer_thickness":layer_thickness,
                        #"distance": distance,
                        #"velocity": velocity,
                        "images": imgDir
                    }
                    #print(printInfo)
                    self.runPrintWorker = PrintJob(printInfo, self.zaberAxes)
                    self.runPrintWorker.signals.status.connect(self.log)
                    self.runPrintWorker.signals.error.connect(self.runPrintError)
                    self.runPrintWorker.signals.finished.connect(lambda: self.log("Finished print"))
                    self.threadpool.start(self.runPrintWorker)

                    self.runPrintButton.setText("ABORT PRINT")

        elif self.runPrintButton.text() == "ABORT PRINT":
            self.runPrintWorker.stop()
            self.log("Aborted print")
            self.runPrintButton.setText("Run Print")
        return
    
    def runPrintError(self, error):
        """
        Displays an error message dialog box and logs the error.

        Parameters:
        - error: A tuple containing the error message.

        Returns:
        None
        """
        self.runPrintWorker.stop()
        self.runPrintButton.setText("Run Print")
        
        # Launch a dialog box with the error
        errorBox = QMessageBox()
        errorBox.setText(error[0])
        errorBox.setIcon(QMessageBox.Critical)
        errorBox.setWindowTitle("Error")
        errorBox.setStandardButtons(QMessageBox.Ok)
        errorBox.exec()

        self.log(f"{error}")
        return
    
    def loadImages(self):
        """
        Opens a file dialog to select a directory and sets the selected directory path to the imageDirLineEdit widget.

        Returns:
            None
        """
        directory = QFileDialog.getExistingDirectory(self, "Select Directory")
        if not directory:
            print("No directory selected")
            self.imageDirLineEdit.setText("")
        else:
            self.imageDirLineEdit.setText(directory)
        return


if __name__ == "__main__":
    """Main function to run the application."""
    app = QApplication(sys.argv)
    widget = MainWindow() #these two are necessary to call the Qt created GUI
    widget.show()

    def exitCode():
        # ignore exceptions when exiting
        try:
            widget.projectorWorker.stop()
            widget.axesWorker.stop()
            print("Exiting")
        except Exception as e:
            return

    app.aboutToQuit.connect(exitCode)
    app.exec()