import json
import logging
import os

import requests

from settings import CAT_API_URL

logger = logging.getLogger('root')

GET_URL_ERROR_TEMPLATE = 'Ошибка при получении URL картинки с котиком {error}'
GET_FILE_SIZE_ERROR_TEMPLATE = 'Ошибка при получении размера файла с котиком {error}'
JSON_WRITE_ERROR_TEMPLATE = 'Ошибка при записи данных в файл {filename}'


def get_file_url(text_for_image: str) -> str:
    """
    Отправляет запрос с текстом к API с картинками котиков
    и возвращает url картинки из ответа
    """
    params = {'json': 'true'}
    try:
        response = requests.get(
            f'{CAT_API_URL}{text_for_image}', params=params, timeout=30)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        message = GET_URL_ERROR_TEMPLATE.format(error=str(e))
        logger.error(message)
        raise Exception(message)
    url = response.json()['url']
    return url


def get_file_size_by_url(url: str) -> int | None:
    """
    Возвращает размер картинки по url
    """
    try:
        response = requests.get(url, timeout=30)
    except requests.exceptions.RequestException as e:
        message = GET_FILE_SIZE_ERROR_TEMPLATE.format(error=str(e))
        logger.error(message)
        raise Exception(message)
    size = response.headers.get('Content-Length')
    return int(size) if size else size


def added_data_to_json(filename: str, data: dict) -> None:
    """
    Если файл существует, считывает его и дозаписывет данные новой картинки,
    если не существует, то создает новый файл с данными картинки.
    """
    existing_data = {}
    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as file:
            try:
                existing_data = json.load(file)
            except json.JSONDecodeError:
                logger.error(f'Ошибка при чтении файла {filename}')
                existing_data = {}

    existing_data.update(data)
    with open(filename, 'w', encoding='utf-8') as file:
        try:
            json.dump(existing_data, file, indent=4, ensure_ascii=False)
        except Exception as e:
            message = JSON_WRITE_ERROR_TEMPLATE.format(filename=filename)
            logger.error(message)
            raise Exception(message)
