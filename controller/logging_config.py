import logging

def setup_logging():
    logging.basicConfig(
        filename='cache/app.log',
        filemode='a',
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.DEBUG
    )
    logging.getLogger("comtypes").setLevel(logging.WARNING)
    logging.getLogger("pygrabber").setLevel(logging.WARNING)
