import argparse
import os
from pathlib import Path

from cpl.file_server_client import AsyncServerClient, SyncServerClient
from cpl.loader.base import Loaders
from cpl.loader.async_loader import AsyncConcurrentLoader
from cpl.loader.threaded_loader import ThreadedConcurrentLoader


# Определяем аргументы командной строки
parser = argparse.ArgumentParser(
    prog="Concurrent Pictures Loader",
    description="Simple cli app for uploading files to server concurrently",
)

parser.add_argument("source_dir", help="directory path, from where to gather files")
parser.add_argument("target_url", help="url of the target file server")
parser.add_argument(
    "max_concurrent_upload",
    type=int,
    help="maximum of concurrent uploads to server",
)
parser.add_argument(
    "loader_type",
    type=Loaders,
    help=f"type of the loader to use {[l.value for l in Loaders]}",
)


def main():
    # Обработать входные аргументы, выдать подсказку, если аргументы не валидны
    args = parser.parse_args()

    # Проверить наличие директории
    if not os.path.isdir(args.source_dir):
        raise ValueError(f"source_dir {args.source_dir} does not exist")

    # Проверить что число максимальное одновременных загрузок - не меньше нуля
    if args.max_concurrent_upload <= 0:
        raise ValueError("max_concurrent_upload can't be zero or less")

    # Собрать наименования файлов картинок из дериктории source_dir
    # также можно добавить ограничения по форматам - выбирать только
    # файлы с форматом изображения
    p = Path(args.source_dir)
    files = [str(file) for file in p.rglob("*") if file.is_file()]
    print("Found files:")
    for f in files:
        print(f)

    # Инициализировать лоадер в соответствии с выбранным параметром loader_type
    match args.loader_type:
        case Loaders.ASYNC:
            async_client = AsyncServerClient(args.target_url)
            loader = AsyncConcurrentLoader(
                client=async_client, max_simultaneous_load=args.max_concurrent_upload
            )

        case Loaders.THREADED:
            sync_client = SyncServerClient(args.target_url)

            loader = ThreadedConcurrentLoader(
                client=sync_client, max_simultaneous_load=args.max_concurrent_upload
            )

    # запустить лоадер и собрать результаты
    result = loader.load(files)

    # Вывод результатов в консоль
    for r in result:
        print(f"Loaded file {r[0]} with result: {r[1]}")

    return 0


if __name__ == "__main__":
    main()
