import logging
import sys
from PyQt6.QtCore import QtMsgType

logger = logging.getLogger("Notatkie")
logger.setLevel(logging.DEBUG)

console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)


def qt_message_handler(mode: QtMsgType, context: object, message: str) -> None:
    """Przechwytywanie i formatowanie komunikatów z silnika Qt."""
    if "setPointSize" in message:
        logger.warning(f"[Font Warning]: {message}")
    elif "Point size <= 0" in message:
        logger.warning(f"[Font Warning]: {message}")
    else:
        if mode == QtMsgType.QtInfoMsg:
            logger.info(message)
        elif mode == QtMsgType.QtWarningMsg:
            logger.warning(message)
        elif mode == QtMsgType.QtCriticalMsg:
            logger.error(message)
        elif mode == QtMsgType.QtFatalMsg:
            logger.critical(message)
        else:
            logger.debug(message)

def setup_qt_logging() -> None:
    """Podłącza customowy handler dla komunikatów PyQt."""
    from PyQt6.QtCore import qInstallMessageHandler
    qInstallMessageHandler(qt_message_handler)
