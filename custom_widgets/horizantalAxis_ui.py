# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'horizantalAxis.ui'
##
## Created by: Qt User Interface Compiler version 6.6.3
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QComboBox, QLabel, QLineEdit,
    QPushButton, QSizePolicy, QSlider, QWidget)

class Ui_horizantalAxis(object):
    def setupUi(self, horizantalAxis):
        if not horizantalAxis.objectName():
            horizantalAxis.setObjectName(u"horizantalAxis")
        horizantalAxis.resize(563, 64)
        self.inputLinedit = QLineEdit(horizantalAxis)
        self.inputLinedit.setObjectName(u"inputLinedit")
        self.inputLinedit.setGeometry(QRect(430, 40, 51, 21))
        self.LPushButton = QPushButton(horizantalAxis)
        self.LPushButton.setObjectName(u"LPushButton")
        self.LPushButton.setGeometry(QRect(400, 40, 21, 21))
        self.posSlider = QSlider(horizantalAxis)
        self.posSlider.setObjectName(u"posSlider")
        self.posSlider.setEnabled(False)
        self.posSlider.setGeometry(QRect(20, 20, 361, 20))
        self.posSlider.setValue(0)
        self.posSlider.setSliderPosition(0)
        self.posSlider.setOrientation(Qt.Horizontal)
        self.comboBox = QComboBox(horizantalAxis)
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.setObjectName(u"comboBox")
        self.comboBox.setGeometry(QRect(400, 0, 161, 28))
        self.RPushButton = QPushButton(horizantalAxis)
        self.RPushButton.setObjectName(u"RPushButton")
        self.RPushButton.setGeometry(QRect(490, 40, 21, 21))
        self.posLabel = QLabel(horizantalAxis)
        self.posLabel.setObjectName(u"posLabel")
        self.posLabel.setGeometry(QRect(340, 0, 31, 20))
        self.axisLabel = QLabel(horizantalAxis)
        self.axisLabel.setObjectName(u"axisLabel")
        self.axisLabel.setGeometry(QRect(20, 0, 171, 20))

        self.retranslateUi(horizantalAxis)

        QMetaObject.connectSlotsByName(horizantalAxis)
    # setupUi

    def retranslateUi(self, horizantalAxis):
        horizantalAxis.setWindowTitle(QCoreApplication.translate("horizantalAxis", u"Form", None))
        self.inputLinedit.setText(QCoreApplication.translate("horizantalAxis", u"0", None))
        self.LPushButton.setText(QCoreApplication.translate("horizantalAxis", u"<", None))
        self.comboBox.setItemText(0, QCoreApplication.translate("horizantalAxis", u"Move relative (mm)", None))
        self.comboBox.setItemText(1, QCoreApplication.translate("horizantalAxis", u"Move absolute (mm)", None))
        self.comboBox.setItemText(2, QCoreApplication.translate("horizantalAxis", u"Move at speed (mm/s)", None))

        self.RPushButton.setText(QCoreApplication.translate("horizantalAxis", u">", None))
        self.posLabel.setText(QCoreApplication.translate("horizantalAxis", u"0", None))
        self.axisLabel.setText(QCoreApplication.translate("horizantalAxis", u"Axis 1", None))
    # retranslateUi

