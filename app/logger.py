import datetime
import inspect


class style:
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    UNDERLINE = '\033[4m'
    RESET = '\033[0m'


class Logger:
    @staticmethod        
    def info(message):
        name_call = inspect.currentframe().f_back.f_code.co_name
        time = str(datetime.datetime.now(datetime.UTC))
        print(f'{name_call}() [{time}] [{style.CYAN}INFO{style.RESET}]  {message}')

    @staticmethod        
    def debug(message):
        name_call = inspect.currentframe().f_back.f_code.co_name
        time = str(datetime.datetime.now(datetime.UTC))
        print(f'{name_call}() [{time}] [{style.MAGENTA}DEBUG{style.RESET}] {message}')

    @staticmethod
    def warning(message):
        name_call = inspect.currentframe().f_back.f_code.co_name
        time = str(datetime.datetime.now(datetime.UTC))
        print(f'{name_call}() [{time}] [{style.YELLOW}WARNING{style.RESET}] {message}')

    @staticmethod
    def error(message):
        name_call = inspect.currentframe().f_back.f_code.co_name
        time = str(datetime.datetime.now(datetime.UTC))
        print(f'{name_call}() [{time}] [{style.RED}ERROR{style.RESET}] {message}')

    @staticmethod        
    def critical(message):
        name_call = inspect.currentframe().f_back.f_code.co_name
        time = str(datetime.datetime.now(datetime.UTC))
        print(f'{name_call}() [{time}] [{style.RED}CRITICAL{style.RESET}] {message}')

