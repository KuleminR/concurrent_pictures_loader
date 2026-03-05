# Simple concurrent files loader app

## Usage

Install with

```
poetry install
```

Then run

```
poetry run cpl <source_dir> <target_server_url> <max_concurrent_upload> <loader_type>
```

Arguments:

* source_dir - directory with files for uploading
* target_server_url - url of the file server to upload files to
* max_concurrent_upload - maximum number of concurrently uploading files
* loader_type - type of the loader to use ('async' or 'threaded')

## Running tests

```
poetry run pytest ./tests/
```
