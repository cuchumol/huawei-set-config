import pandas as pd, os
from setup_logger import logger
from set_config import set_config

if __name__ == '__main__':
    filename = input('Enter filename in directory tables:   ')
    if os.path.isfile(filename):
        df = pd.read_csv('filename')
        set_config('set_ntp', df)
    else:
        logger.info(f"File {filename} doesn't exist in tables.")
        
        