import time
import uvicorn
import threading

from frontend.start_ui import ui_start

FAStAPI_URL = 'http://127.0.0.1:8000'

def start_fastapi():
    config = uvicorn.Config(
        'backend.api_server:app',
        host = '127.0.0.1',
        port = 8000,
        log_level = 'info',
        timeout_graceful_shutdown = 10
    )

    server = uvicorn.Server(config)

    server_thread = threading.Thread(
        target = server.run,
        name = 'FastAPI'
    )

    server_thread.start()

    return server, server_thread

def wait_for_fast_api_response(server, server_thread, timeout = 15):
    start_time = time.monotonic()

    while time.monotonic() - start_time < timeout:
        if server.started:
            return

        if not server_thread.is_alive():
            raise RuntimeError('FastAPI failed to start')

        time.sleep(0.1)

    raise TimeoutError('FastAPI server failed to start, timeout')

def main():
    server, server_thread = start_fastapi()

    try:
        wait_for_fast_api_response(server, server_thread)
        print('GamerQ FastAPI server running')

        ui_start()

    except KeyboardInterrupt:
        pass

    finally:
        print('\nStopping GamerQ')
        print('Stopping FastAPI Server')

        server.should_exit = True
        server_thread.join()

        print('FastAPI server has stopped')

if __name__ == '__main__':
    main()