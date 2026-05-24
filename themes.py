# plik: themes.py

LIGHT_THEME = """
    QMainWindow, QDialog { background-color: #f3f3f3; color: #333333; }
    QTextEdit { background-color: #ffffff; color: #333333; border: 1px solid #cccccc; border-radius: 8px; padding: 5px; }
    QTextEdit:disabled { background-color: #eeeeee; }
    QTreeWidget { background-color: #f9f9f9; color: #333333; border: 1px solid #cccccc; border-radius: 8px; padding: 5px; }
    QHeaderView { background-color: #e0e0e0; border: none; }
    QHeaderView::section { background-color: #e0e0e0; color: #333333; border: none; padding: 4px; font-weight: bold; font-size: 13pt; qproperty-alignment: 'AlignCenter'; } 
    QTreeWidget::item:hover { background-color: #e0e0e0; border-radius: 4px; }
    QTreeWidget::item:selected { background-color: #0078D7; color: white; border-radius: 4px; }
    QToolBar { background-color: #f3f3f3; border: none; border-bottom: 1px solid #cccccc; padding: 5px; color: #333333; }
    QToolBar QToolButton { padding: 4px; border-radius: 4px; color: #333333; }
    QToolBar QToolButton:hover { background-color: #e0e0e0; }
    QToolBar::separator { background-color: #cccccc; width: 1px; margin: 4px 10px; } 
    QMenuBar { background-color: #f3f3f3; color: #333333; border-bottom: 1px solid #cccccc; }
    QMenuBar::item { color: #333333; }
    QMenuBar::item:selected { background-color: #e0e0e0; border-radius: 4px; }
    QMenu { background-color: #ffffff; color: #333333; border: 1px solid #cccccc; }
    QMenu::item { color: #333333; padding: 6px 24px 6px 24px; }
    QMenu::item:selected { background-color: #0078D7; color: white; }
    QSplitter::handle { background-color: #cccccc; width: 2px; }
    QPushButton { background-color: #e0e0e0; color: #333333; border: 1px solid #ccc; padding: 5px 15px; border-radius: 4px; }
    QPushButton:hover { background-color: #d0d0d0; }
    QLineEdit { background-color: #ffffff; color: #333333; border: 1px solid #ccc; padding: 4px 8px; border-radius: 4px; font-size: 13pt; }
    QComboBox { background-color: #ffffff; color: #333333; border: 1px solid #ccc; padding: 4px; border-radius: 4px; min-width: 60px; }
    QComboBox QAbstractItemView { background-color: #ffffff; color: #333333; selection-background-color: #0078D7; selection-color: white; outline: none; border: 1px solid #ccc; }
    QStatusBar { background-color: #e0e0e0; color: #333333; border-top: 1px solid #cccccc; }
    QStatusBar QLabel { color: #333333; background-color: transparent; padding-left: 10px; padding-bottom: 2px; }
    QScrollBar:vertical { border: none; background: transparent; width: 12px; margin: 0px; }
    QScrollBar::handle:vertical { background: #cccccc; border-radius: 6px; min-height: 30px; }
    QScrollBar::handle:vertical:hover { background: #aaaaaa; }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; background: none; }
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
    QScrollBar:horizontal { border: none; background: transparent; height: 12px; margin: 0px; }
    QScrollBar::handle:horizontal { background: #cccccc; border-radius: 6px; min-width: 30px; }
    QScrollBar::handle:horizontal:hover { background: #aaaaaa; }
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0px; background: none; }
    QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background: transparent; }
    #breadcrumbs { color: #222222; font-size: 16pt; padding: 10px 5px 15px 5px; font-weight: bold; qproperty-alignment: 'AlignCenter'; }
    QTableWidget { background-color: #ffffff; color: #333333; gridline-color: #e0e0e0; border: 1px solid #cccccc; border-radius: 8px; font-size: 13pt; }
    QTableWidget::item { padding: 5px; border-bottom: 1px solid #e0e0e0; font-size: 13pt; }
    QTableWidget::item:selected { background-color: #e3f2fd; color: #0d47a1; }
    QTableCornerButton::section { background-color: #f3f3f3; border: none; }
    QToolButton { background-color: transparent; border: none; border-radius: 8px; font-size: 14pt; }
    QToolButton:hover { background-color: #e0e0e0; }
    QToolButton:pressed { background-color: #d0d0d0; }
    #SidebarFrame { background-color: #e8e8e8; border-right: 1px solid #cccccc; }
    #BtnNotes, #BtnLists { font-size: 18pt; border: none; border-radius: 10px; margin: 5px; text-align: center; }
    #BtnNotes:checked, #BtnLists:checked { background-color: #0078D7; color: white; }
    #BtnNotes:hover:!checked, #BtnLists:hover:!checked { background-color: #d0d0d0; }
    #BtnNewGlobal { background-color: #0078D7; color: white; font-family: 'Arial'; font-size: 14pt; font-weight: bold; border-radius: 14px; border: none; width: 28px; height: 28px; margin: 2px; padding: 0px; }
    #BtnNewGlobal:hover { background-color: #005a9e; }
    #BtnZoom { background-color: #f0f0f0; border: 1px solid #ccc; border-radius: 4px; font-weight: bold; font-size: 12pt; }
    #BtnZoom:hover { background-color: #e0e0e0; border-color: #999; }
    QCalendarWidget QToolButton::menu-indicator { image: none; }
    QTabWidget#RibbonWidget::pane { border-top: 1px solid #cccccc; }
    QTabWidget#RibbonWidget QTabBar::tab { padding: 5px 15px; background: transparent; border: none; color: #333333; }
    QTabWidget#RibbonWidget QTabBar::tab:selected { border-bottom: 2px solid #0078D7; color: #0078D7; }
    QTabWidget#RibbonWidget QGroupBox { border: none; border-right: 1px solid #cccccc; margin-top: 0px; margin-bottom: 15px; padding-top: 0px; padding-bottom: 5px; }
    QTabWidget#RibbonWidget QGroupBox::title { subcontrol-origin: margin; subcontrol-position: bottom center; padding: 0 3px; color: #666666; font-size: 10pt; }
    QTabWidget#RibbonWidget QToolButton { border: 1px solid transparent; padding: 4px 6px; font-size: 13pt; border-radius: 4px; color: #333333; }
    QTabWidget#RibbonWidget QToolButton:hover { background-color: #e5f1fb; border: 1px solid #cce4f7; }
    QTabWidget#RibbonWidget QToolButton::menu-indicator { image: none; }
"""

DARK_THEME = """
    QMainWindow, QDialog { background-color: #1e1e1e; color: #d4d4d4; }
    QTextEdit { background-color: #252526; color: #d4d4d4; border: 1px solid #3c3c3c; border-radius: 8px; padding: 5px; }
    QTextEdit:disabled { background-color: #1e1e1e; }
    QTreeWidget { background-color: #252526; color: #d4d4d4; border: 1px solid #3c3c3c; border-radius: 8px; padding: 5px; }
    QHeaderView { background-color: #333333; border: none; }
    QHeaderView::section { background-color: #333333; color: #d4d4d4; border: none; padding: 4px; font-weight: bold; font-size: 13pt; qproperty-alignment: 'AlignCenter'; } 
    QTreeWidget::item:hover { background-color: #2a2d2e; border-radius: 4px; }
    QTreeWidget::item:selected { background-color: #094771; color: white; border-radius: 4px; }
    QToolBar { background-color: #1e1e1e; border: none; border-bottom: 1px solid #3c3c3c; padding: 5px; color: #d4d4d4; }
    QToolBar QToolButton { padding: 4px; border-radius: 4px; color: #d4d4d4; }
    QToolBar QToolButton:hover { background-color: #3e3e42; }
    QToolBar::separator { background-color: #3c3c3c; width: 1px; margin: 4px 10px; } 
    QMenuBar { background-color: #1e1e1e; color: #d4d4d4; border-bottom: 1px solid #3c3c3c; }
    QMenuBar::item { color: #d4d4d4; }
    QMenuBar::item:selected { background-color: #3e3e42; border-radius: 4px; }
    QMenu { background-color: #252526; color: #d4d4d4; border: 1px solid #3c3c3c; }
    QMenu::item { color: #d4d4d4; padding: 6px 24px 6px 24px; }
    QMenu::item:selected { background-color: #094771; color: white; }
    QSplitter::handle { background-color: #3c3c3c; width: 2px; }
    QPushButton { background-color: #3c3c3c; color: white; border: 1px solid #555; padding: 5px 15px; border-radius: 4px; }
    QPushButton:hover { background-color: #505050; }
    QLineEdit { background-color: #3c3c3c; color: white; border: 1px solid #555; padding: 4px 8px; border-radius: 4px; font-size: 13pt; }
    QComboBox { background-color: #3c3c3c; color: white; border: 1px solid #555; padding: 4px; border-radius: 4px; min-width: 60px; }
    QComboBox QAbstractItemView { background-color: #3c3c3c; color: white; selection-background-color: #094771; selection-color: white; outline: none; border: 1px solid #555; }
    QStatusBar { background-color: #252526; color: #d4d4d4; border-top: 1px solid #3c3c3c; }
    QStatusBar QLabel { color: #d4d4d4; background-color: transparent; padding-left: 10px; padding-bottom: 2px; }
    QScrollBar:vertical { border: none; background: transparent; width: 12px; margin: 0px; }
    QScrollBar::handle:vertical { background: #555555; border-radius: 6px; min-height: 30px; }
    QScrollBar::handle:vertical:hover { background: #777777; }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; background: none; }
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
    QScrollBar:horizontal { border: none; background: transparent; height: 12px; margin: 0px; }
    QScrollBar::handle:horizontal { background: #555555; border-radius: 6px; min-width: 30px; }
    QScrollBar::handle:horizontal:hover { background: #777777; }
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0px; background: none; }
    QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background: transparent; }
    #breadcrumbs { color: #ffffff; font-size: 16pt; padding: 10px 5px 15px 5px; font-weight: bold; qproperty-alignment: 'AlignCenter'; }
    QTableWidget { background-color: #252526; color: #d4d4d4; gridline-color: #3c3c3c; border: 1px solid #3c3c3c; border-radius: 8px; font-size: 13pt; }
    QTableWidget::item { padding: 5px; font-size: 13pt; }
    QTableWidget::item:selected { background-color: #094771; color: white; }
    QTableCornerButton::section { background-color: #1e1e1e; border: none; }
    QToolButton { background-color: transparent; border: none; border-radius: 8px; font-size: 14pt; color: #d4d4d4; }
    QToolButton:hover { background-color: #3e3e42; }
    QToolButton:pressed { background-color: #505050; }
    #SidebarFrame { background-color: #252526; border-right: 1px solid #3c3c3c; }
    #BtnNotes, #BtnLists { font-size: 18pt; border: none; border-radius: 10px; margin: 5px; color: #d4d4d4; text-align: center; }
    #BtnNotes:checked, #BtnLists:checked { background-color: #094771; color: white; }
    #BtnNotes:hover:!checked, #BtnLists:hover:!checked { background-color: #3e3e42; }
    #BtnNewGlobal { background-color: #0078D7; color: white; font-family: 'Arial'; font-size: 14pt; font-weight: bold; border-radius: 14px; border: none; width: 28px; height: 28px; margin: 2px; padding: 0px; }
    #BtnNewGlobal:hover { background-color: #005a9e; }
    #BtnZoom { background-color: #3e3e42; color: #d4d4d4; border: 1px solid #555; border-radius: 4px; font-weight: bold; font-size: 12pt; }
    #BtnZoom:hover { background-color: #4e4e52; border-color: #777; }
    QCalendarWidget QToolButton::menu-indicator { image: none; }
    QCalendarWidget QWidget#qt_calendar_navigationbar { background-color: #0078D7; }
    QCalendarWidget QToolButton { color: white; font-weight: bold; }
    QCalendarWidget QAbstractItemView:enabled { color: #d4d4d4; background-color: #252526; selection-background-color: #094771; selection-color: white; }
    QCalendarWidget QAbstractItemView:disabled { color: #555555; }
    QTabWidget#RibbonWidget::pane { border-top: 1px solid #3c3c3c; }
    QTabWidget#RibbonWidget QTabBar::tab { padding: 5px 15px; background: transparent; border: none; color: #d4d4d4; }
    QTabWidget#RibbonWidget QTabBar::tab:selected { border-bottom: 2px solid #0078D7; color: #0078D7; }
    QTabWidget#RibbonWidget QGroupBox { border: none; border-right: 1px solid #3c3c3c; margin-top: 0px; margin-bottom: 15px; padding-top: 0px; padding-bottom: 5px; }
    QTabWidget#RibbonWidget QGroupBox::title { subcontrol-origin: margin; subcontrol-position: bottom center; padding: 0 3px; color: #aaaaaa; font-size: 10pt; }
    QTabWidget#RibbonWidget QToolButton { border: 1px solid transparent; padding: 4px 6px; font-size: 13pt; border-radius: 4px; color: #d4d4d4; }
    QTabWidget#RibbonWidget QToolButton:hover { background-color: #3e3e42; border: 1px solid #555555; }
    QTabWidget#RibbonWidget QToolButton::menu-indicator { image: none; }
"""
