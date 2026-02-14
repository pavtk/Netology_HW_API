import logging
import logging.config

from tqdm import tqdm

from client import YandexDiskClient
from settings import AUTH_TOKEN
from utils.common_func import (
    added_data_to_json,
    get_file_size_by_url,
    get_file_url
)

logging.config.fileConfig('../log/logging.conf')

logger = logging.getLogger('root')


def main():
    logger.info('Приложение запущено')
    text_for_image = input('Введите текст для картинки: ')
    token = input('Введите токен для работы с Яндекс диском: ')
    if not token:
        token = AUTH_TOKEN
    with tqdm(total=100, desc='Обработка') as pbar:
        client = YandexDiskClient(token)
        pbar.update(10)
        client.create_folder()
        pbar.update(20)

        filename = client.get_filename(text_for_image)
        pbar.update(10)

        image_url = get_file_url(text_for_image)
        pbar.update(20)

        client.upload_file_by_url(filename, image_url)
        pbar.update(30)

        filesize = get_file_size_by_url(image_url)
        pbar.update(5)

        added_data_to_json('../result.json', {filename: filesize})
        pbar.update(5)


if __name__ == '__main__':
    main()
