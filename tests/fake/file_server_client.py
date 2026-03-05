import asyncio
import time
from cpl.file_server_client import AsyncServerClient, ServerLoadResult, SyncServerClient


# Фейковый клиент для тестов загрузки
# Реализует интерфейс FileServerClient
# Основное требование - возможность получить доступ к состоянию в тестах
# для проверки корректной загрузки файлов
class FakeAsyncFileServerClient(AsyncServerClient):
    def __init__(self, url):
        super().__init__(url)

        # Внутреннее хранилище для загружаемых файлов
        self._files_dict = {url: []}

    async def upload(self, file) -> ServerLoadResult:
        await asyncio.sleep(1)

        self._files_dict[self.url].append(file.read())

        return (200, "OK")

    def files(self):
        return self._files_dict.get(self.url, [])


class FakeSyncFileServerClient(SyncServerClient):
    def __init__(self, url):
        super().__init__(url)

        # Внутреннее хранилище для загружаемых файлов
        self._files_dict = {url: []}

    def upload(self, file) -> ServerLoadResult:
        time.sleep(1)

        self._files_dict[self.url].append(file.read())

        return (200, "OK")

    def files(self):
        return self._files_dict.get(self.url, [])
