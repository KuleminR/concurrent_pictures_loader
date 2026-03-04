import asyncio
from enum import Enum

from cpl.file_server_client import (
    AsyncServerClient,
    FileServerClient,
    SyncServerClient,
)


# Алиас для возвращаемого типа, для удобства
type LoadResult = list[LoadOneResult]
type LoadOneResult = tuple[str, str]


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
    # и возвращает список кортежей вида <имя_файла> -> <сообщение_с_результатом>.
    # Метод будет запускать процесс заргузки и агрегировать результаты.
    def load(self, files: list[str]) -> LoadResult:
        raise NotImplementedError


# Асинхронная реализация лоадера на основе корутин
class AsyncConcurrentLoader(ConcurrentLoader):
    def __init__(self, client: AsyncServerClient, max_simultanious_load: int):
        super().__init__(client, max_simultanious_load)

        # Для ограничения количества одновременных сеансов загрузок файлов
        # используем семафор, так как он предоставляет нативный способ
        # ограничения выполнения корутин
        self._sem = asyncio.Semaphore(self.max_simultanious_load)

    def load(self, files: list[str]) -> LoadResult:
        return asyncio.run(self._async_load(files))

    async def _async_load(self, files: list[str]) -> LoadResult:
        # Создаем корутины для загрузки каждого отдельного файла.
        # Так как корутины достаточно легковесны, а одновременное количество
        # запросов к серверу у нас ограничено - допустимо запустить корутины сразу для всех файлов.
        # Но при увеличении количества файлов до порядка сотен тысяч - лучше
        # разбить их на батчи, и запускать корутины только для текущего батча.
        coroutines = [self._async_load_one(file) for file in files]

        # Ожидаем окончания работы всех корутин
        result = await asyncio.gather(*coroutines)
        return result

    async def _async_load_one(self, filename: str) -> LoadOneResult:
        # Перед загрузкой ожидаем, когда у семафора появятся доступные "билеты"
        # таким образом одновременно загрузка может происходить максимум - в max_simultanious_load корутинах
        async with self._sem:
            with open(filename, "rb") as f:
                result = await self.client.upload(f)

        return (filename, result[1])


# Реализация на основе тредов
class ThreadedConcurrentLoader(ConcurrentLoader):
    def __init__(self, client: SyncServerClient, max_simultanious_load: int):
        super().__init__(client, max_simultanious_load)

    def load(self, files: list[str]) -> LoadResult:
        pass
