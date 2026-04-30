from datetime import datetime

class Logger:
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    CYAN = "\033[94m"
    MAGENTA = "\033[95m"
    RESET = "\033[0m"

    @staticmethod
    def _log(msg, color):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"{Logger.CYAN}[{timestamp}]{Logger.RESET} {color}{msg}{Logger.RESET}")

    @staticmethod
    def info(msg): Logger._log(msg, Logger.CYAN)
    @staticmethod
    def success(msg): Logger._log(msg, Logger.GREEN)
    @staticmethod
    def error(msg): Logger._log(msg, Logger.RED)
    @staticmethod
    def warning(msg): Logger._log(msg, Logger.YELLOW)
    @staticmethod
    def scan(msg): Logger._log(msg, Logger.MAGENTA)

    @staticmethod
    def progress(msg): Logger._log(msg, Logger.YELLOW)