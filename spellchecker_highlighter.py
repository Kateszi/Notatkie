from PyQt6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QFont
import re

try:
    import enchant
    # Try to load Polish dictionary, fallback to English
    if enchant.dict_exists("pl_PL"):
        dictionary = enchant.Dict("pl_PL")
    elif enchant.dict_exists("en_US"):
        dictionary = enchant.Dict("en_US")
    else:
        dictionary = None
except ImportError:
    dictionary = None

class SpellCheckerHighlighter(QSyntaxHighlighter):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.fmt = QTextCharFormat()
        self.fmt.setUnderlineStyle(QTextCharFormat.UnderlineStyle.SpellCheckUnderline)
        self.fmt.setUnderlineColor(QColor("red"))

    def highlightBlock(self, text):
        if not dictionary:
            return

        # Simple word regex
        for match in re.finditer(r'\b[^\W\d_]+\b', text):
            word = match.group()
            # Ignore purely uppercase or very short words if you want, but enchant handles it
            if not dictionary.check(word):
                self.setFormat(match.start(), match.end() - match.start(), self.fmt)
