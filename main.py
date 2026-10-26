import subprocess
import sys
import time
import urllib.request

from frontend.start_ui import ui_start

FAStAPI_URL = 'http://127.0.0.1:8000'
#FASTAPI_DOCS = f'{FAStAPI_URL}/docs'

def start_fastapi():
    process = subprocess.Popen(
        [
            sys.executable,
            '-m',
            'uvicorn',
            'backend.api_server:app',
            '--host',
            '127.0.0.1',
            '--port',
            '8000'
        ]
    )

    return process

def wait_for_fastapi_response():
    while True:
        try:
            urllib.request.urlopen(FAStAPI_URL)
            break
        except Exception:
            time.sleep(0.5)

def main():
    fastapi_process = start_fastapi()

    try:
        wait_for_fastapi_response()

        ui_start()

        print('GamerQ FastAPI server running')

        fastapi_process.wait()

    except KeyboardInterrupt:
        print('\nStopping GamerQ')

    finally:
        print('Stopping FastAPI Server')
        fastapi_process.terminate()

        try:
            fastapi_process.wait(timeout = 5)
        except subprocess.TimeoutExpired:
            fastapi_process.kill()

if __name__ == '__main__':
    main()