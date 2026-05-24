# Notatkie

Notatkie to profesjonalna, minimalistyczna aplikacja do zarządzania notatkami i listami zadań (Kanban), zbudowana w oparciu o framework **PyQt6** oraz język **Python 3.10+**. Projekt został zaprojektowany z myślą o architekturze **MVC** (Model-View-Controller) i kodzie zgodnym z zasadami **SOLID** i **Clean Architecture**.

## Funkcjonalności
- 📄 Edytor tekstu Rich Text (RTF/HTML) z szerokim wachlarzem narzędzi formatowania (Wstążka typu Ribbon).
- 📊 Zarządzanie zadaniami przy użyciu zintegrowanej tablicy Kanban.
- 🌳 Drzewo folderów ułatwiające kategoryzowanie oraz wyszukiwanie wpisów.
- ☁️ Integracja z repozytorium chmurowym / lokalnym.
- 🌙 Dynamiczny tryb ciemny i jasny (Dark Mode).

## Wymagania i instalacja
1. Pobierz lub sklonuj repozytorium:
   ```bash
   git clone <TWOJ_LINK_DO_REPOZYTORIUM>
   cd Notatkie
   ```

2. Utwórz środowisko wirtualne (zalecane narzędzie `uv` lub klasyczne `venv`):
   ```bash
   python -m venv .venv
   # lub
   uv venv
   ```

3. Zainstaluj wymagane pakiety:
   ```bash
   # Jeśli używasz pip
   pip install -r requirements.txt
   # Jeśli używasz uv (zalecane)
   uv pip install -r pyproject.toml
   ```

4. Uruchom aplikację:
   ```bash
   python main.py
   ```

## Architektura (MVC)
Aplikacja Notatkie używa wzorca MVC:
- **Model** (`core/` oraz `data/`): Zawiera logikę biznesową, autoryzację i warstwę dostępu do danych z podziałem na Chmurę i Zapis Lokalny.
- **View** (`ui/`): Zajmuje się rysowaniem layoutów za pomocą klas `QWidget` i `QMainWindow`. Logika czysto renderująca.
- **Controller** (`ui/controllers/`): Pośredniczy między warstwami, z mapowaniem mixinów operujących bezpośrednio na widżetach (np. drzewo, tabele).

## Licencja
Projekt własnościowy / edukacyjny.
