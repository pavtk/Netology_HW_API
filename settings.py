import os
from dotenv import load_dotenv


load_dotenv()

AUTH_TOKEN = f'OAuth {os.getenv('TOKEN')}'
CAT_API_URL = 'https://cataas.com/cat/cute/says/'
