import os

from dotenv import load_dotenv

load_dotenv()

AUTH_TOKEN = os.getenv('TOKEN')
CAT_API_URL = 'https://cataas.com/cat/cute/says/'
