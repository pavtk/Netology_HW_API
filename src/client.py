import logging
from http import HTTPStatus

import requests

logger = logging.getLogger('client')

CREATE_FOLDER_ERROR_TEMPLATE = 'Ошибка при создании папки: {status_code} - {text}'
GET_FILE_NAME_ERROR_TEMPLATE = 'Ошибка при получении имени файла: {error}'
UPLOAD_FILE_ERROR_TEMPLATE = 'Ошибка при загрузке файла на диск: {error}'


class YandexDiskClient:
    """
    Клиент для работы с яндекс диском через API
    """
    BASE_URL = 'https://cloud-api.yandex.net/v1/disk/resources'
    BASE_FOLDER = 'PD-144'

    def __init__(self, token):
        self.token = token
        self.headers = {
            'Authorization': f'OAuth {self.token}',
        }

    def create_folder(self, folder_name: str = BASE_FOLDER) -> None:
        """ Создать папку на Яндекс диске"""

        params = {'path': folder_name}
        url = f'{self.BASE_URL}'
        response = requests.put(
            url,
            headers=self.headers,
            params=params,
            timeout=30
        )

        if response.status_code == HTTPStatus.CONFLICT:
            logger.info(f'Папка с именем {folder_name} уже существует')
        elif 200 <= response.status_code < 300:
            logger.info(f'Папка {folder_name} успешно создана')
        else:
            message = CREATE_FOLDER_ERROR_TEMPLATE.format(
                status_code=response.status_code,
                text=response.text
            )
            logger.error(message)
            raise RuntimeError(message)

    def get_filename(self, filename: str, path=BASE_FOLDER) -> str:
        """
        Проверяет существует ли в указанной папке файл с именем {filename}
        если файл существует, добавляет к имени число _{int}
        Возвращает имя файла  
        """
        current_filename = f'{filename}.jpg'
        try:
            response = requests.get(
                self.BASE_URL,
                headers=self.headers,
                params={'path': path},
                timeout=30
            )
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            message = GET_FILE_NAME_ERROR_TEMPLATE.format(error=str(e))
            logger.error(message)
            raise Exception(message)

        files_in_path = [
            file['name']
            for file in response.json()['_embedded']['items']
        ]
        count = 0
        while current_filename in files_in_path:
            count += 1
            current_filename = f'{filename}_{count}.jpg'
        return current_filename

    def upload_file_by_url(self, filename: str, url: str) -> dict:

        params = {
            'path': f'{self.BASE_FOLDER}/{filename}',
            'url': url,
            'json': 'true',
        }
        try:
            response = requests.post(
                url=f'{self.BASE_URL}/upload',
                headers=self.headers,
                params=params,
                timeout=30
            )
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            message = UPLOAD_FILE_ERROR_TEMPLATE.format(error=str(e))
            logger.error(message)
            raise Exception(message)
        return response.json()
