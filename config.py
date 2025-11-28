import os
from dotenv import load_dotenv
load_dotenv()

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
STORAGE_PATH = os.getenv('STORAGE_PATH', './data')
MAX_RETRIES = int(os.getenv('MAX_RETRIES', '2'))
GSTN_BASE_URL = os.getenv('GSTN_BASE_URL')
GSTN_API_KEY = os.getenv('GSTN_API_KEY')
