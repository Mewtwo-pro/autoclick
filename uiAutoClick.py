from PyQt5.QtWidgets import (QApplication,QMainWindow , QShortcut, QLabel,QVBoxLayout , 
    QWidget, QHBoxLayout)
from PyQt5.QtGui import QKeySequence
from PyQt5.QtCore import QObject , pyqtSignal, Qt , QTimer
import json
import sys
import pyautogui
from pynput import mouse
                        
class MouseListenerSignals(QObject): 
    clicked = pyqtSignal(int, int)
    
class Window(QMainWindow):
    def __init__(self):
        super().__init__(parent=None)
        self.setWindowTitle("xClick")
        self.label_mode_tipe = QLabel("mode : ")
        self.label_mode_tipe.setStyleSheet("color: rgb(92,211,222);")
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint) 
        self.master_mode = "click"
        self.mode_click = "capture_click"
        self.label_mode = QLabel(self.mode_click)
        self.label_action = QLabel(".")
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout_mode= QHBoxLayout()
        layout_mode.addWidget(self.label_mode_tipe)
        layout_mode.addWidget(self.label_mode)
        
        layout_memory= QHBoxLayout()
        self.label_memory = QLabel("memory : ")
        self.label_memory.setStyleSheet("color: rgb(92,92,92);")
        self.label_action.setStyleSheet("color: rgb(92,211,92);")
        self.memory = ["A", "B", "C","D"]
        self.label_memory_value= QLabel(self.memory[0])
        layout_memory.addWidget(self.label_memory)
        layout_memory.addWidget(self.label_memory_value)
        self.estado_action = QLabel("off")
        layout.addLayout(layout_mode)
        layout.addLayout(layout_memory)
        layout.addWidget(self.label_action)
        layout.addWidget(self.estado_action)
        
        self.listener = None
        self.signals = MouseListenerSignals()
        self.signals.clicked.connect(self.actualizar_coordenadas)
        self.cord = [0 , 0]
        def atajo (key , evento): 
            self.shortcut = QShortcut(QKeySequence(key) , self) 
            self.shortcut.activated.connect(evento)
        atajo("Space", self.switch_mode)
        atajo("k", self.switch_mode_click)
        atajo("j", self.switch_mode_memory)
        atajo("s", self.save_memory)
        atajo("y", self.acept_query)
        atajo("n", self.cancel_query)
        atajo("Return", self.switch_estado)
        atajo("Backspace", self.set_autoclick)
        self.query = False
    def set_autoclick(self) : 
        if self.mode_click == "auto_click":
            x = self.cord[0]
            y = self.cord[1]
            pyautogui.click(x, y)
            QTimer.singleShot(500, self.back_ui)
        
    def acept_query(self) : 
        if self.query == True :
            memori= self.label_memory_value.text()
            PATH_JSON = "posData.json"
            with open(PATH_JSON, "r", encoding="utf-8") as file:
                memoria = f"memory{memori}"
                data =  json.load(file)
                data[memoria]["x"] = self.cord[0]
                data[memoria]["y"] = self.cord[1]
            with open(PATH_JSON, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4)
            self.label_action.setText(f"guardado en {memori} :)")
            self.query = False
    def cancel_query(self) : 
        if self.query == True :
            self.label_action.setText(f"no action")
            self.query = False
    def save_memory(self) : 
        if self.master_mode == "click":
            if self.mode_click == "capture_click":
                self.query = True
                memori= self.label_memory_value.text()
                self.label_action.setText(f"save pos en {memori} (y/n)")

    def closeEvent(self , event):
        if self.listener: 
            self.listener.stop()
        event.accept()
    def on_click(self, x , y , button , pressed):
        if pressed and button == mouse.Button.left:
            self.signals.clicked.emit(x, y)
    def actualizar_coordenadas(self , x , y) :
        texto = f"click : x = {x} , y ={y}"
        self.cord[0] = x
        self.cord[1] = y
        self.estado_action.setText(texto)
        self.listener.stop()
        self.listener = None
        QTimer.singleShot(1000, self.back_ui)
    def back_ui (self):       
        pyautogui.click(self.ui_pos.x() + 10, self.ui_pos.y() + 10)
        if self.mode_click == "capture_click":
            self.listener = mouse.Listener(on_click=self.on_click)
            self.listener.start()
    def switch_estado(self):
        self.ui_pos= self.pos()
        if self.master_mode == "click":
            if self.mode_click == "capture_click":
                if self.estado_action.text() == "off" :
                    self.listener = mouse.Listener(on_click=self.on_click)
                    self.listener.start()
                    self.estado_action.setText("on : click izquierdo")
                    self.estado_action.setStyleSheet("color: rgb(222,92,92);")
                else : 
                    self.estado_action.setText("off")
                    self.estado_action.setStyleSheet("color: rgb(92,92,92);")
                    if self.listener:
                        self.listener.stop()
                        self.listener = None
                    
    def switch_mode_click(self):
        self.label_mode_tipe.setStyleSheet("color: rgb(92,211,222);")
        self.label_memory.setStyleSheet("color: rgb(92,92,92);")
        self.master_mode = "click"
        
    def switch_mode_memory(self):
        self.label_memory.setStyleSheet("color: rgb(92,211,222);")
        self.label_mode_tipe.setStyleSheet("color: rgb(92,92,92);")
        self.master_mode = "memory"
        
    def cargar_datos(self):
        PATH_JSON = "posData.json"
        with open(PATH_JSON, "r", encoding="utf-8") as file:
            return json.load(file)
                
    def switch_mode(self):
        self.ui_pos= self.pos()
        if self.master_mode == "click":
            if self.mode_click == "capture_click":
                self.estado_action.setText("off")
                self.estado_action.setStyleSheet("color: rgb(92,92,92);")
                if self.listener:
                    self.listener.stop()
                    self.listener = None
                self.mode_click = "auto_click"
                self.jsonData = self.cargar_datos()
                memoria = f"memory{self.label_memory_value.text()}"
                self.cord[0] = self.jsonData[memoria]["x"]
                self.cord[1] = self.jsonData[memoria]["y"]
            else :
                self.mode_click = "capture_click"
            self.label_mode.setText(self.mode_click)
        else :
            valor = self.label_memory_value.text()
            indice = self.memory.index(valor)
            if indice == len(self.memory)- 1 :
                self.label_memory_value.setText(self.memory[0])
            else:
                self.label_memory_value.setText(self.memory[indice+1])
            if self.mode_click == "auto_click" : 
                memoria = f"memory{self.label_memory_value.text()}"
                self.cord[0] = self.jsonData[memoria]["x"]
                self.cord[1] = self.jsonData[memoria]["y"]
            
    
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet("QWidget { font-size: 18pt; }")
    window = Window()
    window.show()
    app.exec()