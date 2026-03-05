from cpl.loader.threaded_loader import ThreadedConcurrentLoader
from fake.file_server_client import FakeSyncFileServerClient


def test_successfull_loading(test_files: list[str]):
    expected_result = [
        ("tests/fixtures/files/1.png", "OK"),
        ("tests/fixtures/files/dogs/3.png", "OK"),
        ("tests/fixtures/files/dogs/2.png", "OK"),
        ("tests/fixtures/files/cats/4.png", "OK"),
        ("tests/fixtures/files/cats/5.png", "OK"),
        ("tests/fixtures/files/cats/6.png", "OK"),
    ]

    # используем фейковый клиент, который хранит загруженные файлы
    # их можно будет проверить после получения результата
    fake_client = FakeSyncFileServerClient("http://example.com")
    loader = ThreadedConcurrentLoader(client=fake_client, max_simultaneous_load=2)

    result = loader.load(test_files)

    # проверим, что вернулось ожидаемое количество сообщений с ожидаемым содержанием
    assert len(result) == len(expected_result)
    for result_item in result:
        assert result_item in expected_result

    # Проверим, что загруженные файлы совпадают с файлами в директории
    # метод сравнения не оптимальный, но может быть оптимизирован под более тяжелые файлы
    for file in test_files:
        with open(file, "rb") as f:
            assert f.read() in fake_client.files()
