from PySide6.QtCore import QThread, Signal, QObject
from PySide6.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget
import sys
import time

class WorkerThread1(QThread):
    send_data = Signal(int)  # Signal ke Thread 2

    def run(self):
        for i in range(1, 6):
            time.sleep(1)  # Simulasi tugas berat
            print(f"Thread 1 mengirim: {i}")
            self.send_data.emit(i)  # Mengirim sinyal ke Thread 2

class WorkerThread2(QThread):
    progress = Signal(str)  # Signal untuk update UI

    def __init__(self):
        super().__init__()
        self.received_value = 0  # Variabel untuk menyimpan data dari Thread 1

    def receive_data_from_thread1(self, value):
        """Slot untuk menerima data dari Thread 1"""
        self.received_value = value  # Simpan nilai dari Thread 1
        print(f"Thread 2 menerima: {value}")

    def run(self):
        for i in range(1, 6):
            time.sleep(1.5)  # Simulasi tugas lain yang lebih lama
            self.progress.emit(f"Thread 2 Processing {self.received_value}")

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.label1 = QLabel("Thread 1: Menunggu", self)
        self.label2 = QLabel("Thread 2: Menunggu", self)

        layout = QVBoxLayout()
        layout.addWidget(self.label1)
        layout.addWidget(self.label2)
        self.setLayout(layout)

        # Inisialisasi Threads
        self.thread1 = WorkerThread1()
        self.thread2 = WorkerThread2()

        # Hubungkan sinyal dari Thread 1 ke Thread 2
        self.thread1.send_data.connect(self.thread2.receive_data_from_thread1)

        # Hubungkan sinyal dari Thread 2 ke UI
        self.thread2.progress.connect(self.update_label2)

        # Jalankan kedua thread
        self.thread1.start()
        self.thread2.start()

    def update_label2(self, value):
        self.label2.setText(value)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
