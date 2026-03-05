import httpx

# Общий тип результата загрузки файла клиентом
# Вид: (http-код, сообщение)
type ServerLoadResult = tuple[int, str]


# Определим общий класс для клиента загрузки файлов на сервер
# В данном случае конкретная реализация не важна, но точно
# потребуются разные реализации для асинхронного загрузчика и загрузчика,
# использующего мультитрединг.
# Для корректной работы асинхронного загрузчика необходим
# асинхронный клиент, иначе тред, в котором запущен event_loop
# будет блокироваться клиентом.
class FileServerClient:
    def __init__(self, url):
        self.url = url

    def upload(self, file) -> ServerLoadResult:
        raise NotImplementedError


class AsyncServerClient(FileServerClient):
    def __init__(self, url):
        super().__init__(url)

    async def upload(self, file) -> ServerLoadResult:
        async with httpx.AsyncClient() as client:
            files = {"upload-file": file}

            r = await client.post(self.url, files=files)

        return (r.status_code, r.text)


class SyncServerClient(FileServerClient):
    def __init__(self, url):
        super().__init__(url)

    def upload(self, file) -> ServerLoadResult:
        files = {"upload-file": file}

        r = httpx.post(self.url, files=files)

        return (r.status_code, r.text)
