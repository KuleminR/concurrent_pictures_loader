import asyncio
import traceback

from cpl.loader.base import ConcurrentLoader, LoadOneResult, LoadResult
from cpl.file_server_client import AsyncServerClient


# Асинхронная реализация лоадера на основе корутин
class AsyncConcurrentLoader(ConcurrentLoader):
    def __init__(self, client: AsyncServerClient, max_simultaneous_load: int):
        super().__init__(client, max_simultaneous_load)

        # Для ограничения количества одновременных сеансов загрузок файлов
        # используем семафор, так как он предоставляет нативный способ
        # ограничения выполнения корутин
        self._sem = asyncio.Semaphore(self.max_simultaneous_load)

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
        return await asyncio.gather(*coroutines)

    async def _async_load_one(self, filename: str) -> LoadOneResult:
        # Перед загрузкой ожидаем, когда у семафора появятся доступные "билеты"
        # таким образом одновременно загрузка может происходить максимум - в max_simultaneous_load корутинах
        async with self._sem:
            try:
                # Здесь используем блокирующий вызов, что допустимо для небольших файлов
                # но если понадобится загружать более объемные файлы - лучше запускать загрузку файла
                # в память в отдельном треде, чтобы не блокировать event_loop
                with open(filename, "rb") as f:
                    result = await self.client.upload(f)

                return (filename, result[1])
            except Exception as e:
                traceback.print_exception(e)

                return (filename, str(e))
