# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'temperatureGraph.ui'
##
## Created by: Qt User Interface Compiler version 6.6.2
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
from PySide6.QtWidgets import (QApplication, QHBoxLayout, QSizePolicy, QWidget)

class Ui_TemperatureGraph(object):
    def setupUi(self, TemperatureGraph):
        if not TemperatureGraph.objectName():
            TemperatureGraph.setObjectName(u"TemperatureGraph")
        TemperatureGraph.resize(350, 350)
        self.horizontalLayoutWidget = QWidget(TemperatureGraph)
        self.horizontalLayoutWidget.setObjectName(u"horizontalLayoutWidget")
        self.horizontalLayoutWidget.setGeometry(QRect(9, 9, 331, 331))
        self.mainLayout = QHBoxLayout(self.horizontalLayoutWidget)
        self.mainLayout.setObjectName(u"mainLayout")
        self.mainLayout.setContentsMargins(0, 0, 0, 0)

        self.retranslateUi(TemperatureGraph)

        QMetaObject.connectSlotsByName(TemperatureGraph)
    # setupUi

    def retranslateUi(self, TemperatureGraph):
        TemperatureGraph.setWindowTitle(QCoreApplication.translate("TemperatureGraph", u"Form", None))
    # retranslateUi

