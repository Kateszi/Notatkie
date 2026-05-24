import os
import json
import sys
from typing import List, Dict, Any, Optional
from core.interfaces import ILocalRepository
from core.entities import AppConfig
from utils.logger import logger

def get_app_directory() -> str:
    """Zwraca folder roboczy aplikacji."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


class LocalRepository(ILocalRepository):
    """Implementacja repozytorium do obsługi plików lokalnych."""
    
    def __init__(self) -> None:
        self.data_dir = os.path.join(get_app_directory(), "data")
        os.makedirs(self.data_dir, exist_ok=True)
        
        self.config_file = os.path.join(self.data_dir, "config.json")
        self.backup_file = os.path.join(self.data_dir, "notebook.json")

    def save_config(self, config: AppConfig) -> None:
        """Zapisuje ustawienia aplikacji."""
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(config.to_dict(), f, indent=4)
            logger.info("Zapisano ustawienia aplikacji lokalnie.")
        except Exception as e:
            logger.error(f"Błąd zapisu ustawień: {e}")

    def load_config(self) -> Optional[AppConfig]:
        """Wczytuje ustawienia aplikacji."""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return AppConfig.from_dict(data)
            except Exception as e:
                logger.error(f"Błąd odczytu ustawień: {e}")
        return None

    def save_backup(self, data_list: List[Dict[str, Any]]) -> None:
        """Zapisuje lokalną kopię zapasową (backup)."""
        tmp = self.backup_file + ".tmp"
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data_list, f, sort_keys=True, ensure_ascii=False, indent=4)
            os.replace(tmp, self.backup_file)
            logger.info("Zapisano backup lokalny.")
        except Exception as e:
            logger.error(f"Błąd lokalnego zapisu backupu: {e}")

    def load_backup(self) -> Optional[List[Dict[str, Any]]]:
        """Pobiera dane z lokalnej kopii zapasowej."""
        if os.path.exists(self.backup_file):
            try:
                with open(self.backup_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    logger.info("Wczytano backup lokalny.")
                    return data
            except Exception as e:
                logger.error(f"Błąd odczytu backupu: {e}")
        return None
