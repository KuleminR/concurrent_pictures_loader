from enum import Enum

from file_server_client import FileServerClient


# Алиас для возвращаемого типа, для удобства
type LoadResult = list[tuple[str, str]]


# Доступные типы загрузчиков в енумераторе
class Loaders(Enum):
    ASYNC = "async"
    THREADED = "threaded"


# Определим общий интерфейс для загрузчика файла
# В конструкторе передаем клиент для файлового сервера
# это позволит меньше зависеть от реализации клиента,
# что поможет, например, при тестировании,
# так как можно будет создать "фейковый" клиент специально под тесты
class ConcurrentLoader:
    def __init__(self, client: FileServerClient, max_simultanious_load: int):
        self.client = client
        self.max_simultanious_load = max_simultanious_load

    # Метод загрузки принимает список имен файлов
    # и возвращает список кортежей вида <имя_файла> -> <сообщение_с_результатом>
    # Метод будет запускать процесс заргузки и агрегировать результаты
    def load(self, files: list[str]) -> LoadResult:
        raise NotImplementedError


# Асинхронная реализация лоадера на основе корутин
class AsyncConcurrentLoader(ConcurrentLoader):
    def __init__(self, client: FileServerClient, max_simultanious_load: int):
        super().__init__(client, max_simultanious_load)

    def load(self, files: list[str]) -> LoadResult:
        pass


# Реализация на основе тредов
class ThreadedConcurrentLoader(ConcurrentLoader):
    def __init__(self, client: FileServerClient, max_simultanious_load: int):
        super().__init__(client, max_simultanious_load)

    def load(self, files: list[str]) -> LoadResult:
        pass
