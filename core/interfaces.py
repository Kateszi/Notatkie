from abc import ABC, abstractmethod
from typing import List, Dict, Any, Tuple, Optional
from PyQt6.QtCore import pyqtSignal, QObject
from core.entities import NoteNode, AppConfig


class ICloudRepository(QObject):
    """
    Interfejs do operacji chmurowych.
    Musimy dziedziczyć po QObject, aby obsługiwać pyqtSignal (QThread).
    """
    # Sygnały dla zapisywania
    save_finished = pyqtSignal(bool, str) # success, message
    # Sygnały dla ładowania
    load_finished = pyqtSignal(bool, list, str) # success, data_list, message

    @abstractmethod
    def save_data(self, data_list: List[Dict[str, Any]]) -> None:
        pass

    @abstractmethod
    def load_data(self) -> None:
        pass

    @abstractmethod
    def is_saving(self) -> bool:
        pass

    @abstractmethod
    def wait_for_save(self) -> None:
        pass


class ILocalRepository(ABC):
    """Interfejs do zapisywania lokalnego (konfiguracja, backup)."""

    @abstractmethod
    def save_config(self, config: AppConfig) -> None:
        pass

    @abstractmethod
    def load_config(self) -> Optional[AppConfig]:
        pass

    @abstractmethod
    def save_backup(self, data_list: List[Dict[str, Any]]) -> None:
        pass

    @abstractmethod
    def load_backup(self) -> Optional[List[Dict[str, Any]]]:
        pass
