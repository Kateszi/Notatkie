from PyQt6.QtWidgets import QTabWidget, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QToolButton, QGroupBox, QFontComboBox, QComboBox, QColorDialog, QFrame, QMenu
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon, QFont

class RibbonWidget(QTabWidget):
    def __init__(self, actions_handler, parent=None):
        super().__init__(parent)
        self.actions_handler = actions_handler
        self.setFixedHeight(140)
        # Style przeniesione do themes.py dla wsparcia trybu ciemnego
        self.setObjectName("RibbonWidget")

        # Tab: Plik
        self.tab_file = QWidget()
        self.setup_file_tab()
        self.addTab(self.tab_file, "Plik")

        # Tab: Narzędzia główne
        self.tab_home = QWidget()
        self.setup_home_tab()
        self.addTab(self.tab_home, "Narzędzia główne")

        # Tab: Wstawianie
        self.tab_insert = QWidget()
        self.setup_insert_tab()
        self.addTab(self.tab_insert, "Wstawianie")

        # Tab: Projektowanie
        self.tab_design = QWidget()
        self.setup_design_tab()
        self.addTab(self.tab_design, "Projektowanie")

    def setup_file_tab(self):
        layout = QHBoxLayout(self.tab_file)
        layout.setContentsMargins(5, 0, 5, 5)
        layout.setSpacing(10)

        # Historia Aktywności
        group_history = QGroupBox("Historia Aktywności")
        layout_history = QHBoxLayout()
        layout_history.setContentsMargins(5, 5, 5, 5)
        self.combo_recent = QComboBox()
        self.combo_recent.setMinimumWidth(200)
        self.combo_recent.addItem("Brak ostatnich notatek...")
        # Kiedy użytkownik zmieni notatkę w ComboBoxie, odpalamy metodę z głównego okna
        self.combo_recent.activated.connect(lambda idx: self.actions_handler.open_recent_note(idx) if hasattr(self.actions_handler, 'open_recent_note') else None)
        layout_history.addWidget(self.combo_recent)
        group_history.setLayout(layout_history)
        layout.addWidget(group_history)

        # Eksport
        group_export = QGroupBox("Eksport")
        layout_export = QHBoxLayout()
        layout_export.setContentsMargins(5, 5, 5, 5)
        
        btn_export = QToolButton()
        btn_export.setText("📤 Eksportuj")
        btn_export.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_export.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu_export = QMenu(btn_export)
        menu_export.addAction("📕 do PDF").triggered.connect(lambda: self.actions_handler.export_document("pdf") if hasattr(self.actions_handler, 'export_document') else None)
        menu_export.addAction("📘 do ODT (MS Word)").triggered.connect(lambda: self.actions_handler.export_document("odt") if hasattr(self.actions_handler, 'export_document') else None)
        btn_export.setMenu(menu_export)
        
        layout_export.addWidget(btn_export)
        group_export.setLayout(layout_export)
        layout.addWidget(group_export)

        # Import
        group_import = QGroupBox("Import")
        layout_import = QHBoxLayout()
        layout_import.setContentsMargins(5, 5, 5, 5)
        
        btn_import = QToolButton()
        btn_import.setText("📥 Importuj")
        btn_import.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_import.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu_import = QMenu(btn_import)
        menu_import.addAction("📕 z PDF").triggered.connect(lambda: self.actions_handler.import_document("pdf") if hasattr(self.actions_handler, 'import_document') else None)
        menu_import.addAction("📘 z ODT (MS Word)").triggered.connect(lambda: self.actions_handler.import_document("odt") if hasattr(self.actions_handler, 'import_document') else None)
        btn_import.setMenu(menu_import)
        
        layout_import.addWidget(btn_import)
        group_import.setLayout(layout_import)
        layout.addWidget(group_import)

        # Drukuj
        group_print = QGroupBox("Drukuj")
        layout_print = QHBoxLayout()
        layout_print.setContentsMargins(5, 5, 5, 5)
        btn_print = QToolButton(); btn_print.setText("🖨️ Drukuj"); btn_print.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_print.clicked.connect(lambda: self.actions_handler.print_document() if hasattr(self.actions_handler, 'print_document') else None)
        layout_print.addWidget(btn_print)
        group_print.setLayout(layout_print)
        layout.addWidget(group_print)

        layout.addStretch()

    def setup_home_tab(self):
        layout = QHBoxLayout(self.tab_home)
        layout.setContentsMargins(5, 0, 5, 5)
        layout.setSpacing(10)

        # Sekcja: Czcionka
        group_font = QGroupBox("Czcionka")
        layout_font = QVBoxLayout()
        layout_font.setContentsMargins(5, 5, 5, 5)
        layout_font.setSpacing(2)
        
        row1 = QHBoxLayout()
        row1.setSpacing(2)
        self.font_box = QFontComboBox()
        self.font_box.setMinimumWidth(150)
        self.font_box.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.font_box.currentFontChanged.connect(lambda f: self.actions_handler.text_editor.setCurrentFont(f) if hasattr(self.actions_handler, "text_editor") else None)
        self.size_box = QComboBox()
        self.size_box.addItems([str(i) for i in range(8, 72, 2)])
        self.size_box.setCurrentText("12")
        self.size_box.currentTextChanged.connect(lambda s: self.actions_handler.text_editor.setFontPointSize(float(s)) if hasattr(self.actions_handler, "text_editor") else None)
        
        self.btn_inc_font = QToolButton(); self.btn_inc_font.setText("A^"); self.btn_inc_font.setToolTip("Powiększ czcionkę"); self.btn_inc_font.clicked.connect(self.actions_handler.increase_font_size if hasattr(self.actions_handler, 'increase_font_size') else lambda: None)
        self.btn_dec_font = QToolButton(); self.btn_dec_font.setText("Av"); self.btn_dec_font.setToolTip("Zmniejsz czcionkę"); self.btn_dec_font.clicked.connect(self.actions_handler.decrease_font_size if hasattr(self.actions_handler, 'decrease_font_size') else lambda: None)
        self.btn_clear = QToolButton(); self.btn_clear.setText("A🧹"); self.btn_clear.setToolTip("Wyczyść formatowanie"); self.btn_clear.clicked.connect(lambda: self.actions_handler.clear_formatting() if hasattr(self.actions_handler, 'clear_formatting') else None)
        
        row1.addWidget(self.font_box); row1.addWidget(self.size_box); row1.addWidget(self.btn_inc_font); row1.addWidget(self.btn_dec_font); row1.addWidget(self.btn_clear)
        row1.addStretch()

        row2 = QHBoxLayout()
        row2.setSpacing(2)
        self.btn_bold = QToolButton(); self.btn_bold.setText("B"); self.btn_bold.setToolTip("Pogrubienie"); self.btn_bold.setCheckable(True); self.btn_bold.clicked.connect(lambda: self.actions_handler.apply_bold() if hasattr(self.actions_handler, 'apply_bold') else None); font_b = self.btn_bold.font(); font_b.setBold(True); self.btn_bold.setFont(font_b)
        self.btn_italic = QToolButton(); self.btn_italic.setText("I"); self.btn_italic.setToolTip("Kursywa"); self.btn_italic.setCheckable(True); self.btn_italic.clicked.connect(lambda: self.actions_handler.apply_italic() if hasattr(self.actions_handler, 'apply_italic') else None); font_i = self.btn_italic.font(); font_i.setItalic(True); self.btn_italic.setFont(font_i)
        self.btn_under = QToolButton(); self.btn_under.setText("U"); self.btn_under.setToolTip("Podkreślenie"); self.btn_under.setCheckable(True); self.btn_under.clicked.connect(lambda: self.actions_handler.apply_underline() if hasattr(self.actions_handler, 'apply_underline') else None); font_u = self.btn_under.font(); font_u.setUnderline(True); self.btn_under.setFont(font_u)
        self.btn_strike = QToolButton(); self.btn_strike.setText("ab"); self.btn_strike.setToolTip("Przekreślenie"); self.btn_strike.setCheckable(True); self.btn_strike.clicked.connect(lambda: self.actions_handler.apply_strikethrough() if hasattr(self.actions_handler, 'apply_strikethrough') else None); font_s = self.btn_strike.font(); font_s.setStrikeOut(True); self.btn_strike.setFont(font_s)
        self.btn_sub = QToolButton(); self.btn_sub.setText("x₂"); self.btn_sub.setToolTip("Indeks dolny"); self.btn_sub.setCheckable(True); self.btn_sub.clicked.connect(self.actions_handler.apply_subscript if hasattr(self.actions_handler, 'apply_subscript') else lambda: None)
        self.btn_super = QToolButton(); self.btn_super.setText("x²"); self.btn_super.setToolTip("Indeks górny"); self.btn_super.setCheckable(True); self.btn_super.clicked.connect(self.actions_handler.apply_superscript if hasattr(self.actions_handler, 'apply_superscript') else lambda: None)
        self.btn_hl = QToolButton(); self.btn_hl.setText("ab🖌️"); self.btn_hl.setToolTip("Kolor wyróżnienia tekstu"); self.btn_hl.clicked.connect(self.actions_handler.apply_highlight if hasattr(self.actions_handler, 'apply_highlight') else lambda: None)
        self.btn_color = QToolButton(); self.btn_color.setText("A🎨"); self.btn_color.setToolTip("Kolor czcionki"); self.btn_color.clicked.connect(lambda: self.actions_handler.apply_color() if hasattr(self.actions_handler, 'apply_color') else None)
        
        for btn in [self.btn_bold, self.btn_italic, self.btn_under, self.btn_strike, self.btn_sub, self.btn_super, self.btn_hl, self.btn_color]: row2.addWidget(btn)
        row2.addStretch()

        layout_font.addLayout(row1)
        layout_font.addLayout(row2)
        group_font.setLayout(layout_font)
        layout.addWidget(group_font)

        # Sekcja: Akapit
        group_para = QGroupBox("Akapit")
        layout_para = QVBoxLayout()
        layout_para.setContentsMargins(5, 5, 5, 5)
        layout_para.setSpacing(2)
        
        row3 = QHBoxLayout()
        row3.setSpacing(2)
        btn_list_ul = QToolButton(); btn_list_ul.setText("•"); btn_list_ul.setToolTip("Lista punktowa"); btn_list_ul.clicked.connect(lambda: self.actions_handler.insert_bullet_list() if hasattr(self.actions_handler, 'insert_bullet_list') else None)
        btn_list_ol = QToolButton(); btn_list_ol.setText("1."); btn_list_ol.setToolTip("Lista numerowana"); btn_list_ol.clicked.connect(lambda: self.actions_handler.insert_numbered_list() if hasattr(self.actions_handler, 'insert_numbered_list') else None)
        btn_dec_ind = QToolButton(); btn_dec_ind.setText("⇤"); btn_dec_ind.setToolTip("Zmniejsz wcięcie"); btn_dec_ind.clicked.connect(self.actions_handler.decrease_indent if hasattr(self.actions_handler, 'decrease_indent') else lambda: None)
        btn_inc_ind = QToolButton(); btn_inc_ind.setText("⇥"); btn_inc_ind.setToolTip("Zwiększ wcięcie"); btn_inc_ind.clicked.connect(self.actions_handler.increase_indent if hasattr(self.actions_handler, 'increase_indent') else lambda: None)
        btn_adv_para = QToolButton(); btn_adv_para.setText("⚙️"); btn_adv_para.setToolTip("Zaawansowane ustawienia akapitu"); btn_adv_para.clicked.connect(self.actions_handler.show_paragraph_dialog if hasattr(self.actions_handler, 'show_paragraph_dialog') else lambda: None)
        for btn in [btn_list_ul, btn_list_ol, btn_dec_ind, btn_inc_ind, btn_adv_para]: row3.addWidget(btn)
        row3.addStretch()

        row4 = QHBoxLayout()
        row4.setSpacing(2)
        btn_left = QToolButton(); btn_left.setText("←"); btn_left.setToolTip("Wyrównaj do lewej"); btn_left.clicked.connect(lambda: self.actions_handler.align_left() if hasattr(self.actions_handler, 'align_left') else None)
        btn_center = QToolButton(); btn_center.setText("↔"); btn_center.setToolTip("Wyśrodkuj"); btn_center.clicked.connect(lambda: self.actions_handler.align_center() if hasattr(self.actions_handler, 'align_center') else None)
        btn_right = QToolButton(); btn_right.setText("→"); btn_right.setToolTip("Wyrównaj do prawej"); btn_right.clicked.connect(lambda: self.actions_handler.align_right() if hasattr(self.actions_handler, 'align_right') else None)
        btn_justify = QToolButton(); btn_justify.setText("≡"); btn_justify.setToolTip("Wyjustuj"); btn_justify.clicked.connect(lambda: self.actions_handler.align_justify() if hasattr(self.actions_handler, 'align_justify') else None)
        for btn in [btn_left, btn_center, btn_right, btn_justify]: row4.addWidget(btn)
        row4.addStretch()
        
        layout_para.addLayout(row3)
        layout_para.addLayout(row4)
        group_para.setLayout(layout_para)
        layout.addWidget(group_para)

        # Sekcja: Style
        group_styles = QGroupBox("Style")
        layout_styles = QHBoxLayout()
        layout_styles.setContentsMargins(5, 5, 5, 5)
        layout_styles.setSpacing(5)
        btn_style_normal = QToolButton(); btn_style_normal.setText("Zwykły\nTekst"); btn_style_normal.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_style_normal.clicked.connect(self.actions_handler.apply_style_normal if hasattr(self.actions_handler, 'apply_style_normal') else lambda: None)
        btn_style_h1 = QToolButton(); btn_style_h1.setText("Nagłówek 1\nDuży"); btn_style_h1.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_style_h1.clicked.connect(self.actions_handler.apply_style_h1 if hasattr(self.actions_handler, 'apply_style_h1') else lambda: None)
        btn_style_h2 = QToolButton(); btn_style_h2.setText("Nagłówek 2\nŚredni"); btn_style_h2.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_style_h2.clicked.connect(self.actions_handler.apply_style_h2 if hasattr(self.actions_handler, 'apply_style_h2') else lambda: None)
        
        font_h1 = btn_style_h1.font(); font_h1.setBold(True); font_h1.setPointSize(12); btn_style_h1.setFont(font_h1)
        font_h2 = btn_style_h2.font(); font_h2.setBold(True); btn_style_h2.setFont(font_h2)
        
        layout_styles.addWidget(btn_style_normal)
        layout_styles.addWidget(btn_style_h1)
        layout_styles.addWidget(btn_style_h2)
        group_styles.setLayout(layout_styles)
        layout.addWidget(group_styles)
        
        # Sekcja: Edytowanie
        group_editing = QGroupBox("Edytowanie")
        layout_editing = QVBoxLayout()
        layout_editing.setContentsMargins(5, 5, 5, 5)
        layout_editing.setSpacing(2)
        
        btn_undo = QToolButton()
        btn_undo.setText("⟲ Cofnij")
        btn_undo.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        btn_undo.setMinimumWidth(90)
        btn_undo.clicked.connect(lambda: self.actions_handler.text_editor.undo() if hasattr(self.actions_handler, 'text_editor') else None)
        
        btn_redo = QToolButton()
        btn_redo.setText("⟳ Przywróć")
        btn_redo.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        btn_redo.setMinimumWidth(90)
        btn_redo.clicked.connect(lambda: self.actions_handler.text_editor.redo() if hasattr(self.actions_handler, 'text_editor') else None)
        
        btn_search = QToolButton()
        btn_search.setText("🔍 Szukaj")
        btn_search.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        btn_search.setMinimumWidth(90)
        btn_search.clicked.connect(self.actions_handler.open_search_dialog if hasattr(self.actions_handler, 'open_search_dialog') else lambda: None)
        
        layout_editing.addWidget(btn_undo)
        layout_editing.addWidget(btn_redo)
        layout_editing.addWidget(btn_search)
        layout_editing.addStretch()
        group_editing.setLayout(layout_editing)
        layout.addWidget(group_editing)

        layout.addStretch()

    def setup_insert_tab(self):
        layout = QHBoxLayout(self.tab_insert)
        layout.setContentsMargins(5, 0, 5, 5)
        layout.setSpacing(10)

        # Sekcja: Strony
        group_pages = QGroupBox("Strony")
        layout_pages = QHBoxLayout()
        layout_pages.setContentsMargins(5, 5, 5, 5)
        btn_blank = QToolButton(); btn_blank.setText("📄 Pusta strona"); btn_blank.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_blank.clicked.connect(self.actions_handler.insert_page_break if hasattr(self.actions_handler, 'insert_page_break') else lambda: None)
        btn_break = QToolButton(); btn_break.setText("✂️ Podział strony"); btn_break.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_break.clicked.connect(self.actions_handler.insert_page_break if hasattr(self.actions_handler, 'insert_page_break') else lambda: None)
        for btn in [btn_blank, btn_break]: layout_pages.addWidget(btn)
        group_pages.setLayout(layout_pages)
        layout.addWidget(group_pages)

        # Sekcja: Tabele
        group_tables = QGroupBox("Tabele")
        layout_tables = QHBoxLayout()
        layout_tables.setContentsMargins(5, 5, 5, 5)
        btn_table = QToolButton(); btn_table.setText("🔲 Tabela"); btn_table.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_table.clicked.connect(self.actions_handler.insert_table_dialog if hasattr(self.actions_handler, 'insert_table_dialog') else lambda: None)
        layout_tables.addWidget(btn_table)
        group_tables.setLayout(layout_tables)
        layout.addWidget(group_tables)

        # Sekcja: Ilustracje
        group_illus = QGroupBox("Ilustracje")
        layout_illus = QHBoxLayout()
        layout_illus.setContentsMargins(5, 5, 5, 5)
        btn_img = QToolButton(); btn_img.setText("🖼️ Obraz"); btn_img.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_img.clicked.connect(self.actions_handler.insert_image_from_dialog if hasattr(self.actions_handler, 'insert_image_from_dialog') else lambda: None)
        btn_shapes = QToolButton(); btn_shapes.setText("🔺 Kształty"); btn_shapes.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_shapes.clicked.connect(lambda: self.actions_handler.show_not_implemented_dialog("Kształty") if hasattr(self.actions_handler, 'show_not_implemented_dialog') else None)
        btn_icons = QToolButton(); btn_icons.setText("⭐ Ikony"); btn_icons.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_icons.clicked.connect(lambda: self.actions_handler.show_not_implemented_dialog("Ikony") if hasattr(self.actions_handler, 'show_not_implemented_dialog') else None)
        btn_chart = QToolButton(); btn_chart.setText("📊 Wykres"); btn_chart.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_chart.clicked.connect(self.actions_handler.insert_chart_dialog if hasattr(self.actions_handler, 'insert_chart_dialog') else lambda: None)
        btn_screen = QToolButton(); btn_screen.setText("📸 Zrzut"); btn_screen.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_screen.clicked.connect(lambda: self.actions_handler.show_not_implemented_dialog("Zrzut Ekranu") if hasattr(self.actions_handler, 'show_not_implemented_dialog') else None)
        for btn in [btn_img, btn_shapes, btn_icons, btn_chart, btn_screen]: layout_illus.addWidget(btn)
        group_illus.setLayout(layout_illus)
        layout.addWidget(group_illus)
        
        # Sekcja: Multimedia i Linki
        group_media = QGroupBox("Multimedia i Linki")
        layout_media = QHBoxLayout()
        layout_media.setContentsMargins(5, 5, 5, 5)
        btn_video = QToolButton(); btn_video.setText("▶️ Wideo"); btn_video.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_video.clicked.connect(lambda: self.actions_handler.show_not_implemented_dialog("Wideo Online") if hasattr(self.actions_handler, 'show_not_implemented_dialog') else None)
        btn_link = QToolButton(); btn_link.setText("🔗 Hiperłącze"); btn_link.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_link.clicked.connect(self.actions_handler.insert_hyperlink_dialog if hasattr(self.actions_handler, 'insert_hyperlink_dialog') else lambda: None)
        btn_bookmark = QToolButton(); btn_bookmark.setText("🔖 Zakładka"); btn_bookmark.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_bookmark.clicked.connect(lambda: self.actions_handler.show_not_implemented_dialog("Zakładki") if hasattr(self.actions_handler, 'show_not_implemented_dialog') else None)
        for btn in [btn_video, btn_link, btn_bookmark]: layout_media.addWidget(btn)
        group_media.setLayout(layout_media)
        layout.addWidget(group_media)
        
        # Sekcja: Nagłówek i stopka
        group_hf = QGroupBox("Nagłówek i stopka")
        layout_hf = QHBoxLayout()
        layout_hf.setContentsMargins(5, 5, 5, 5)
        btn_header = QToolButton(); btn_header.setText("⬆️ Nagłówek"); btn_header.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_header.clicked.connect(lambda: self.actions_handler.show_not_implemented_dialog("Nagłówki Stron") if hasattr(self.actions_handler, 'show_not_implemented_dialog') else None)
        btn_footer = QToolButton(); btn_footer.setText("⬇️ Stopka"); btn_footer.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_footer.clicked.connect(lambda: self.actions_handler.show_not_implemented_dialog("Stopki Stron") if hasattr(self.actions_handler, 'show_not_implemented_dialog') else None)
        btn_pagenum = QToolButton(); btn_pagenum.setText("🔢 Numer"); btn_pagenum.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_pagenum.clicked.connect(lambda: self.actions_handler.show_not_implemented_dialog("Numeracja Stron") if hasattr(self.actions_handler, 'show_not_implemented_dialog') else None)
        for btn in [btn_header, btn_footer, btn_pagenum]: layout_hf.addWidget(btn)
        group_hf.setLayout(layout_hf)
        layout.addWidget(group_hf)

        layout.addStretch()

    def setup_design_tab(self):
        layout = QHBoxLayout(self.tab_design)
        layout.setContentsMargins(5, 0, 5, 5)
        layout.setSpacing(10)

        # Sekcja: Formatowanie dokumentu
        group_format = QGroupBox("Formatowanie dokumentu")
        layout_format = QHBoxLayout()
        layout_format.setContentsMargins(5, 5, 5, 5)
        
        btn_theme = QToolButton()
        btn_theme.setText("🎨 Motywy")
        btn_theme.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_theme.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu = QMenu()
        for t in ["Klasyczny", "Ciemny", "Sepia", "Hacker"]:
            action = menu.addAction(t)
            action.triggered.connect(lambda checked, name=t: self.actions_handler.set_document_theme(name) if hasattr(self.actions_handler, 'set_document_theme') else None)
        btn_theme.setMenu(menu)
        layout_format.addWidget(btn_theme)
        
        btn_colors = QToolButton(); btn_colors.setText("🖌️ Kolory"); btn_colors.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_colors.clicked.connect(self.actions_handler.apply_document_colors if hasattr(self.actions_handler, 'apply_document_colors') else lambda: None)
        btn_fonts = QToolButton(); btn_fonts.setText("Aa Czcionki"); btn_fonts.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_fonts.clicked.connect(self.actions_handler.apply_document_fonts if hasattr(self.actions_handler, 'apply_document_fonts') else lambda: None)
        btn_spacing = QToolButton(); btn_spacing.setText("↕ Odstępy akapitu"); btn_spacing.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_spacing.clicked.connect(self.actions_handler.show_paragraph_dialog if hasattr(self.actions_handler, 'show_paragraph_dialog') else lambda: None)
        btn_effects = QToolButton(); btn_effects.setText("✨ Efekty"); btn_effects.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_effects.clicked.connect(lambda: self.actions_handler.show_not_implemented_dialog("Efekty Specjalne") if hasattr(self.actions_handler, 'show_not_implemented_dialog') else None)
        
        for btn in [btn_colors, btn_fonts, btn_spacing, btn_effects]: layout_format.addWidget(btn)
        group_format.setLayout(layout_format)
        layout.addWidget(group_format)

        # Sekcja: Tło strony
        group_bg = QGroupBox("Tło strony")
        layout_bg = QHBoxLayout()
        layout_bg.setContentsMargins(5, 5, 5, 5)
        btn_watermark = QToolButton(); btn_watermark.setText("💧 Znak wodny"); btn_watermark.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_watermark.clicked.connect(self.actions_handler.apply_watermark_dialog if hasattr(self.actions_handler, 'apply_watermark_dialog') else lambda: None)
        btn_pagecolor = QToolButton(); btn_pagecolor.setText("📄 Kolor strony"); btn_pagecolor.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_pagecolor.clicked.connect(self.actions_handler.apply_page_color if hasattr(self.actions_handler, 'apply_page_color') else lambda: None)
        btn_pageborder = QToolButton(); btn_pageborder.setText("🔲 Obramowania"); btn_pageborder.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        btn_pageborder.clicked.connect(self.actions_handler.apply_page_borders if hasattr(self.actions_handler, 'apply_page_borders') else lambda: None)
        for btn in [btn_watermark, btn_pagecolor, btn_pageborder]: layout_bg.addWidget(btn)
        group_bg.setLayout(layout_bg)
        layout.addWidget(group_bg)

        layout.addStretch()
