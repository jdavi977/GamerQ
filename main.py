import subprocess
import sys
import time
import urllib.request
import uvicorn
import threading

from frontend.start_ui import ui_start

FAStAPI_URL = 'http://127.0.0.1:8000'
#FASTAPI_DOCS = f'{FAStAPI_URL}/docs'

def start_fastapi():
    # process = subprocess.Popen(
    #     [
    #         sys.executable,
    #         '-m',
    #         'uvicorn',
    #         'backend.api_server:app',
    #         '--host',
    #         '127.0.0.1',
    #         '--port',
    #         '8000'
    #     ]
    # )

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

        # return process
    return server, server_thread



# def wait_for_fastapi_response(process, timeout = 15):
#     # while True:
#     #     try:
#     #         urllib.request.urlopen(FAStAPI_URL)
#     #         break
#     #     except Exception:
#     #         time.sleep(0.5)

#     start_time = time.monotonic()

#     while time.monotonic() - start_time < timeout:
#         if process.poll() is not None:
#             raise RuntimeError('FastAPI process stopped unexpectedly')

#         try:
#             with urllib.request.urlopen(
#                 f'{FAStAPI_URL}/openapi.json', timeout = 1
#             ):
#                 return
#         except Exception:
#             time.sleep(0.5)

#     return TimeoutError('FastAPi Server failed to start')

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
    # fastapi_process = start_fastapi()

    server, server_thread = start_fastapi()

    try:
        # wait_for_fastapi_response(fastapi_process)
        wait_for_fast_api_response(server, server_thread)

        #was here befeor: ui_start

        print('GamerQ FastAPI server running')

        ui_start()

    except KeyboardInterrupt:
        # print('\nStopping GamerQ')
        pass

    finally:
        # print('Stopping FastAPI Server')

        # if fastapi_process.poll() is None:
        #     fastapi_process.terminate()

        #     try:
        #         fastapi_process.wait(timeout = 5)
        #     except subprocess.TimeoutExpired:
        #         fastapi_process.kill()
        #         fastapi_process.wait()

        # print('FastAPI server has stopped')

        print('\nStopping GamerQ')
        print('Stopping FastAPI Server')

        server.should_exit = True
        server_thread.join()

        print('FastAPI server has stopped')

if __name__ == '__main__':
    main()