import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont

from core.notebook_service import NotebookService
from data.local_repository import LocalRepository
from data.cloud_repository import CloudRepository
from ui.main_window import MainWindow
from ui.controllers.main_controller import MainController
from utils.logger import setup_qt_logging

def main() -> None:
    # 1. Konfiguracja logowania i aplikacji
    app = QApplication(sys.argv)
    setup_qt_logging()
    
    app_font = QFont("Segoe UI", 11)
    if app_font.pointSize() <= 0: 
        app_font.setPointSize(11)
    app.setFont(app_font)
    
    # 2. Composition Root - Wstrzykiwanie Zależności (DI)
    
    # Warstwa Danych
    local_repo = LocalRepository()
    cloud_repo = CloudRepository()
    
    # Warstwa Logiki Biznesowej
    notebook_service = NotebookService(cloud_repo=cloud_repo, local_repo=local_repo)
    
    # Warstwa Widoku
    main_window = MainWindow()
    
    # Warstwa Kontrolera (łączy widok z logiką)
    # Dodajemy referencję do kontrolera, by Python GC go nie usunął
    main_controller = MainController(view=main_window, notebook_service=notebook_service)
    
    # 3. Uruchomienie interfejsu
    main_window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
