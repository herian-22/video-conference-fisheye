import logging
import os

def setup_logging():
    log_dir = 'cache'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    logging.basicConfig(
        filename=os.path.join(log_dir, 'app.log'),
        filemode='a',
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.DEBUG
    )
    logging.getLogger("comtypes").setLevel(logging.WARNING)
    logging.getLogger("pygrabber").setLevel(logging.WARNING)
