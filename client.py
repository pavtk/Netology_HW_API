import logging
from http import HTTPStatus

import requests
from requests.models import Response

logger = logging.getLogger('client')

CREATE_FOLDER_ERROR_TEMPLATE = 'Ошибка при создании папки: {status_code} - {text}'
GET_FILE_NAME_ERROR_TEMPLATE = 'Ошибка при получении имени файла: {error}'
UPLOAD_FILE_ERROR_TEMPLATE = 'Ошибка при загрзуке файла на диск: {error}'


class YandexDiskClient:
    """
    Клиент для работы с яндекс диском через API
    """
    BASE_URL = 'https://cloud-api.yandex.net/v1/disk/resources'
    BASE_FOLDER = 'PD-144'

    def __init__(self, token):
        self.token = token
        self.headers = {
            'Authorization': self.token,
        }

    def create_folder(self, folder_name: str = BASE_FOLDER) -> None:
        """ Создать папку на Яндекс диске"""

        params = {'path': folder_name}
        url = f'{self.BASE_URL}'
        response = requests.put(
            url,
            headers=self.headers,
            params=params
        )
        if response.status_code not in (HTTPStatus.CONFLICT, HTTPStatus.CREATED):
            message = CREATE_FOLDER_ERROR_TEMPLATE.format(
                status_code=response.status_code,
                text=response.text
            )
            logger.error(message)
            raise RuntimeError(message)
        elif response.status_code == HTTPStatus.CONFLICT:
            logger.info(f'Папка с именем {folder_name} уже существует')
        else:
            logger.info(f'Папка {folder_name} успешно создана')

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
                params={'path': path}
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

    def upload_file_by_url(self, filename: str, url: str) -> Response:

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
            )
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            message = UPLOAD_FILE_ERROR_TEMPLATE.format(error=str(e))
            logger.error(message)
            raise Exception(message)
        print(type(response))
        return response
