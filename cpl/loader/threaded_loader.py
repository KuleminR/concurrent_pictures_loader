import concurrent.futures
import traceback

from cpl.loader.base import ConcurrentLoader, LoadOneResult, LoadResult
from cpl.file_server_client import SyncServerClient


# Реализация на основе тредов
class ThreadedConcurrentLoader(ConcurrentLoader):
    def __init__(self, client: SyncServerClient, max_simultaneous_load: int):
        super().__init__(client, max_simultaneous_load)

    def load(self, files: list[str]) -> LoadResult:
        # Для ограничения одновременной загрузки используем ThreadPoolExecutor
        # Он ограничит максимальное число воркеров, что даст нам ограничение по количеству
        # одновременных сеансов загрузки файлов + ограничит количество создаваемых тредов
        # (это важно так как треды дороже корутин)
        with concurrent.futures.ThreadPoolExecutor(
            max_workers=self.max_simultaneous_load
        ) as executor:
            # собираем future'ы для обработки результатов далее
            futures = [executor.submit(self._sync_upload_one, file) for file in files]

        results = []

        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())

        return results

    def _sync_upload_one(self, filename) -> LoadOneResult:
        try:
            # реализация почти не отличается от аналога в async loader
            # но здесь не нужен семафор, так как одновременная загрузка
            # ограничена тред пулом
            with open(filename, "rb") as f:
                result = self.client.upload(f)

                return (filename, result[1])
        except Exception as e:
            traceback.print_exception(e)

            return (filename, str(e))
