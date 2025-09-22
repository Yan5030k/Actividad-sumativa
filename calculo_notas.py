"""
Aplicación: Registro de notas por trimestres
Descripción:
- Un profesor registra las notas (0–10) de un alumno en 3 trimestres.
- Cada trimestre tiene componentes con porcentajes diferentes.
- Se calcula la nota de cada trimestre (en escala 0–10) y el promedio final (promedio de T1, T2 y T3, en escala 0–10).
- Tras calcular, se pregunta si desea calcular la nota de otro alumno o cerrar.
Requisitos cubiertos:
- Widgets básicos: QLabel, QLineEdit, QPushButton, QGroupBox, QMessageBox (>=5 en total).
"""
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QDoubleValidator
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QLineEdit, QPushButton,
    QGridLayout, QVBoxLayout, QHBoxLayout, QGroupBox, QMessageBox
)
import sys

def make_validator():
    # Acepta números decimales entre 0 y 10 con 2 decimales
    v = QDoubleValidator(0.0, 10.0, 2)
    v.setNotation(QDoubleValidator.StandardNotation)
    return v

class TrimesterGroup(QGroupBox):
    """
    Grupo reutilizable para capturar 3 componentes de un trimestre con porcentajes fijos.
    """
    def __init__(self, title: str, porcentajes: tuple, nombres=("Examen", "Tareas", "Proyecto")):
        super().__init__(title)
        self.porcentajes = porcentajes  # tuple de porcentajes (suman 100)
        self.inputs = []
        layout = QGridLayout()
        layout.addWidget(QLabel("Componente"), 0, 0)
        layout.addWidget(QLabel("%"), 0, 1)
        layout.addWidget(QLabel("Nota (0–10)"), 0, 2)
        val = make_validator()

        for i, (nombre, porcentaje) in enumerate(zip(nombres, self.porcentajes), start=1):
            layout.addWidget(QLabel(nombre), i, 0)
            layout.addWidget(QLabel(f"{porcentaje}%"), i, 1)
            le = QLineEdit()
            le.setPlaceholderText("0–10")
            le.setValidator(val)
            le.setClearButtonEnabled(True)
            self.inputs.append(le)
            layout.addWidget(le, i, 2)

        self.result_label = QLabel("Trimestre: —")
        self.result_label.setObjectName("trimResult")
        layout.addWidget(self.result_label, len(self.porcentajes) + 1, 0, 1, 3)
        self.setLayout(layout)

    def calcular_nota(self) -> float:
        """
        Calcula la nota del trimestre como suma ponderada en escala 0–10.
        Si hay campos vacíos, los considera 0.
        Las notas de entrada (0-10) se usan directamente con los porcentajes como fracciones.
        """
        total = 0.0
        for le, porcentaje in zip(self.inputs, self.porcentajes):
            try:
                val = float(le.text()) if le.text().strip() else 0.0
            except ValueError:
                val = 0.0
            # Nota en 0-10 multiplicada por fracción del porcentaje (directamente da resultado en 0-10)
            total += val * (porcentaje / 100.0)
        self.result_label.setText(f"Trimestre: {total:.2f}")
        return total

    def limpiar(self):
        for le in self.inputs:
            le.clear()
        self.result_label.setText("Trimestre: —")


class NotasWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Registro de Notas por Trimestres")
        self.setMinimumWidth(840)

        # ======= Definición del "problema" =======
        descripcion = QLabel(
            "Un profesor necesita registrar las notas de un alumno en tres "
            "trimestres. Cada trimestre tiene componentes con distintos porcentajes. "
            "La aplicación calcula la nota de cada trimestre y el promedio final.\n"
            "Formato de notas: 0–10"
        )
        descripcion.setWordWrap(True)

        # ======= Datos de entrada generales =======
        info_box = QGroupBox("Datos del Alumno")
        info_layout = QGridLayout()
        self.le_nombre = QLineEdit()
        self.le_nombre.setPlaceholderText("Nombre del alumno")
        self.le_nombre.setClearButtonEnabled(True)
        info_layout.addWidget(QLabel("Nombre:"), 0, 0)
        info_layout.addWidget(self.le_nombre, 0, 1, 1, 3)
        info_box.setLayout(info_layout)

        # ======= Trimestres con porcentajes diferentes =======
        # T1: Examen 40%, Tareas 30%, Proyecto 30%
        self.t1 = TrimesterGroup("Trimestre 1", porcentajes=(40, 30, 30))
        # T2: Examen 50%, Tareas 20%, Proyecto 30%
        self.t2 = TrimesterGroup("Trimestre 2", porcentajes=(50, 20, 30))
        # T3: Examen 30%, Tareas 30%, Proyecto 40%
        self.t3 = TrimesterGroup("Trimestre 3", porcentajes=(30, 30, 40))

        # ======= Resultados =======
        resultados_box = QGroupBox("Resultados")
        res_layout = QGridLayout()
        self.le_t1 = QLineEdit(); self._config_output(self.le_t1)
        self.le_t2 = QLineEdit(); self._config_output(self.le_t2)
        self.le_t3 = QLineEdit(); self._config_output(self.le_t3)
        self.le_final = QLineEdit(); self._config_output(self.le_final)

        res_layout.addWidget(QLabel("Nota T1:"), 0, 0)
        res_layout.addWidget(self.le_t1, 0, 1)
        res_layout.addWidget(QLabel("Nota T2:"), 1, 0)
        res_layout.addWidget(self.le_t2, 1, 1)
        res_layout.addWidget(QLabel("Nota T3:"), 2, 0)
        res_layout.addWidget(self.le_t3, 2, 1)

        res_layout.addWidget(QLabel("Promedio Final:"), 3, 0)
        res_layout.addWidget(self.le_final, 3, 1)
        resultados_box.setLayout(res_layout)

        # ======= Botones =======
        btn_layout = QHBoxLayout()
        self.btn_calcular = QPushButton("Calcular")
        self.btn_limpiar = QPushButton("Limpiar")
        self.btn_salir = QPushButton("Salir")

        self.btn_calcular.clicked.connect(self.calcular)
        self.btn_limpiar.clicked.connect(self.limpiar_todo)
        self.btn_salir.clicked.connect(self.close)

        btn_layout.addWidget(self.btn_calcular)
        btn_layout.addWidget(self.btn_limpiar)
        btn_layout.addStretch(1)
        btn_layout.addWidget(self.btn_salir)

        # ======= Layout principal =======
        central = QWidget()
        main = QVBoxLayout(central)
        main.addWidget(descripcion)
        main.addWidget(info_box)

        tri_layout = QHBoxLayout()
        tri_layout.addWidget(self.t1)
        tri_layout.addWidget(self.t2)
        tri_layout.addWidget(self.t3)
        main.addLayout(tri_layout)

        main.addWidget(resultados_box)
        main.addLayout(btn_layout)

        self.setCentralWidget(central)

    def _config_output(self, le: QLineEdit):
        le.setReadOnly(True)
        le.setAlignment(Qt.AlignCenter)

    def calcular(self):
        nombre = self.le_nombre.text().strip() or "Alumno"
        t1 = self.t1.calcular_nota()
        t2 = self.t2.calcular_nota()
        t3 = self.t3.calcular_nota()

        final = (t1 + t2 + t3) / 3.0

        self.le_t1.setText(f"{t1:.2f}")
        self.le_t2.setText(f"{t2:.2f}")
        self.le_t3.setText(f"{t3:.2f}")
        self.le_final.setText(f"{final:.2f}")

        # Pregunta final: ¿Calcular otro alumno o cerrar?
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Question)
        msg.setWindowTitle("¿Desea continuar?")
        msg.setText(f"Resultado de {nombre}:\nT1={t1:.2f}, T2={t2:.2f}, T3={t3:.2f}\nPromedio final = {final:.2f}\n\n"
                    "¿Desea calcular la nota de otro alumno?")
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.setDefaultButton(QMessageBox.Yes)
        resp = msg.exec_()
        if resp == QMessageBox.Yes:
            self.limpiar_campos_alumno()
        else:
            self.close()

    def limpiar_campos_alumno(self):
        self.le_nombre.clear()
        self.t1.limpiar()
        self.t2.limpiar()
        self.t3.limpiar()
        self.le_t1.clear(); self.le_t2.clear(); self.le_t3.clear(); self.le_final.clear()
        self.le_nombre.setFocus()

    def limpiar_todo(self):
        self.limpiar_campos_alumno()


app = QApplication(sys.argv)
win = NotasWindow()
win.show()
sys.exit(app.exec_())
