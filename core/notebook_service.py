import json
from typing import List, Dict, Any, Optional
from PyQt6.QtCore import QObject, pyqtSignal

from core.interfaces import ICloudRepository, ILocalRepository
from core.entities import AppConfig
from utils.logger import logger

class NotebookService(QObject):
    """
    Logika biznesowa Notatnika.
    Koordynuje zapis i odczyt, używając wstrzykniętych repozytoriów.
    """
    
    # Sygnały dla UI
    load_finished = pyqtSignal(bool, list, str) # success, data_list, message
    save_finished = pyqtSignal(bool, str)       # success, message

    def __init__(self, cloud_repo: ICloudRepository, local_repo: ILocalRepository):
        super().__init__()
        self.cloud_repo = cloud_repo
        self.local_repo = local_repo
        self._last_data_hash: Optional[int] = None
        
        # Podpinamy sygnały z chmury do naszego serwisu
        self.cloud_repo.save_finished.connect(self._on_cloud_save_finished)
        self.cloud_repo.load_finished.connect(self._on_cloud_load_finished)

    def save_data(self, data_list: List[Dict[str, Any]]) -> None:
        """Zapisuje dane lokalnie (backup) i w chmurze."""
        # Obliczanie hasha, by unikać zbędnych zapisów
        current_data_str = json.dumps(data_list, sort_keys=True, ensure_ascii=False)
        current_hash = hash(current_data_str)
        
        if self._last_data_hash == current_hash:
            self.save_finished.emit(True, "Dane aktualne")
            return
            
        self._last_data_hash = current_hash

        # 1. Zapis lokalny
        self.local_repo.save_backup(data_list)
        
        # 2. Zapis w chmurze
        self.cloud_repo.save_data(data_list)

    def load_data(self) -> None:
        """Rozpoczyna asynchroniczne pobieranie danych z chmury."""
        self.cloud_repo.load_data()

    def _on_cloud_save_finished(self, success: bool, message: str) -> None:
        """Przekazuje wynik zapisu do UI."""
        self.save_finished.emit(success, message)

    def _on_cloud_load_finished(self, success: bool, data_list: list, message: str) -> None:
        """Obsługuje wynik pobierania. Jeśli chmura zawiodła, próbuje z pliku lokalnego."""
        if success:
            # Sukces z chmury - aktualizujemy lokalny backup
            self.local_repo.save_backup(data_list)
            self.load_finished.emit(True, data_list, message)
        else:
            # Błąd z chmury - fallback na lokalny plik
            logger.warning(f"Błąd z chmury: {message}. Próba wczytania lokalnej kopii.")
            local_data = self.local_repo.load_backup()
            if local_data is not None:
                self.load_finished.emit(True, local_data, "Tryb Offline (kopia lokalna)")
            else:
                self.load_finished.emit(False, [], "Brak połączenia i kopii lokalnej")

    def save_config(self, config: AppConfig) -> None:
        """Zapisuje konfigurację."""
        self.local_repo.save_config(config)

    def load_config(self) -> Optional[AppConfig]:
        """Wczytuje konfigurację."""
        return self.local_repo.load_config()

    def wait_for_save(self) -> None:
        """Czeka na zakończenie operacji zapisu (przy zamykaniu)."""
        self.cloud_repo.wait_for_save()
