import logging

from Utilities.config import LOG_DIR


class LogGen:
    @staticmethod
    def loggen():
        logger = logging.getLogger()
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        fhandler = logging.FileHandler(filename=str(LOG_DIR / 'LogReports.log'), mode='a')
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        fhandler.setFormatter(formatter)
        logger.addHandler(fhandler)
        logger.setLevel(logging.INFO)
        return logger

