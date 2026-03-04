from loader import Loaders


def main(
    source_dir: str, target_url: str, max_concurrent_upload: int, loader_type: Loaders
):
    # Собрать наименования файлов картинок из дериктории source_dir
    # Инициализировать лоадер в соответствии с выбранным параметром loader_type
    match loader_type:
        case Loaders.ASYNC:
            pass

        case Loaders.THREADED:
            pass
    result = []
    return result


if __name__ == "__main__":
    # Обработать входные аргументы, выдать подсказку, если аргументы не валидны
    source_dir = "./tmp/pictures"
    target_url = "https://example.com/files"
    max_concurrent_upload = 10
    loader_type = Loaders.ASYNC

    # Точка входа
    result = main(
        source_dir=source_dir,
        target_url=target_url,
        max_concurrent_upload=max_concurrent_upload,
        loader_type=loader_type,
    )

    # Вывод результатов в консоль
    print(result)
