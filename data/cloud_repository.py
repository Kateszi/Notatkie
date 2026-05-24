import os
import json
import requests
from typing import List, Dict, Any, Optional
from PyQt6.QtCore import QThread, pyqtSignal, QByteArray, Qt
from PyQt6.QtWidgets import QApplication
from dotenv import load_dotenv

from core.interfaces import ICloudRepository
from utils.logger import logger

load_dotenv()

API_URL = "https://katsme.pl/Baza_danych_Notatkie/api.php"
API_KEY = os.getenv('KATSME_API_KEY', '')
NOTEBOOK_ID = "moj_glowny_notes"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
    'X-API-Key': API_KEY,
    'X-Notebook-ID': NOTEBOOK_ID
}

class CloudSaveWorker(QThread):
    """Wysyła dane JSON do chmury w osobnym wątku (POST)."""
    finished = pyqtSignal(bool, str)

    def __init__(self, data: List[Dict[str, Any]], url: str = API_URL):
        super().__init__()
        self.data = data
        self.url = url

    def run(self) -> None:
        try:
            response = requests.post(self.url, json=self.data, headers=HEADERS, timeout=15)
            if response.status_code == 200:
                self.finished.emit(True, "Zsynchronizowano")
            else:
                self.finished.emit(False, f"Błąd serwera HTTP {response.status_code}")
        except requests.exceptions.RequestException:
            self.finished.emit(False, "Tryb Offline")


class CloudLoadWorker(QThread):
    """Pobiera dane JSON z chmury w osobnym wątku (GET)."""
    finished = pyqtSignal(bool, list, str)

    def __init__(self, url: str = API_URL):
        super().__init__()
        self.url = url

    def run(self) -> None:
        try:
            response = requests.get(self.url, headers=HEADERS, timeout=15)
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, dict) and data.get("status") == "error":
                    self.finished.emit(False, [], data.get('message'))
                else:
                    self.finished.emit(True, data, "Pobrano dane z chmury")
            else:
                self.finished.emit(False, [], f"Błąd HTTP {response.status_code}")
        except requests.exceptions.RequestException:
            self.finished.emit(False, [], "Brak połączenia z chmurą")


class CloudRepository(ICloudRepository):
    """Implementacja interfejsu ICloudRepository."""

    def __init__(self) -> None:
        super().__init__()
        self._save_worker: Optional[CloudSaveWorker] = None
        self._load_worker: Optional[CloudLoadWorker] = None

    def save_data(self, data_list: List[Dict[str, Any]]) -> None:
        """Zapisuje dane do chmury asynchronicznie."""
        if self._save_worker and self._save_worker.isRunning():
            logger.warning("Trwa już zapis do chmury, nadpisywanie nie jest zalecane.")
            # Opcjonalnie przerwanie lub oczekiwanie
            
        self._save_worker = CloudSaveWorker(data_list)
        self._save_worker.setParent(self) # Zabezpieczenie przed GC
        self._save_worker.finished.connect(self._on_save_finished)
        self._save_worker.start()

    def _on_save_finished(self, success: bool, message: str) -> None:
        self.save_finished.emit(success, message)

    def load_data(self) -> None:
        """Pobiera dane z chmury asynchronicznie."""
        self._load_worker = CloudLoadWorker()
        self._load_worker.setParent(self)
        self._load_worker.finished.connect(self._on_load_finished)
        self._load_worker.start()

    def _on_load_finished(self, success: bool, data_list: list, message: str) -> None:
        self.load_finished.emit(success, data_list, message)

    def is_saving(self) -> bool:
        """Sprawdza czy zapis jest w toku."""
        return self._save_worker is not None and self._save_worker.isRunning()

    def wait_for_save(self) -> None:
        """Blokuje wątek główny w oczekiwaniu na zapis (przydatne przy zamykaniu aplikacji)."""
        if self._save_worker and self._save_worker.isRunning():
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            self._save_worker.wait()
            QApplication.restoreOverrideCursor()


class ImageUploadWorker(QThread):
    finished = pyqtSignal(bool, str)

    def __init__(self, image_data: bytes, image_name: str, url: str = API_URL):
        super().__init__()
        self.image_data = image_data
        self.image_name = image_name
        self.url = url

    def run(self) -> None:
        try:
            files = {'image': (self.image_name, self.image_data, 'image/jpeg')}
            response = requests.post(self.url, files=files, headers=HEADERS, timeout=30)
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "success":
                    self.finished.emit(True, data.get("url"))
                else:
                    self.finished.emit(False, data.get("message", "Nieznany błąd zapisu."))
            else:
                self.finished.emit(False, f"Błąd HTTP {response.status_code}")
        except Exception as e:
            self.finished.emit(False, f"Błąd połączenia: {str(e)}")

class ImageDownloadWorker(QThread):
    """Pobiera zdjęcia w tle, aby edytor się nie zacinał."""
    finished = pyqtSignal(str, QByteArray)

    def __init__(self, url: str):
        super().__init__()
        self.url = url

    def run(self) -> None:
        try:
            response = requests.get(self.url, timeout=15)
            if response.status_code == 200:
                self.finished.emit(self.url, QByteArray(response.content))
        except Exception:
            pass
