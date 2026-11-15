import customtkinter as ctk
import httpx
import threading
import queue

from frontend.app import run_app


def import_games(steam_id_entry, status_label, loading_bar, import_button, saved_data_button, open_saved_data):
    steam_id = steam_id_entry.get().strip()

    if not steam_id:
        status_label.configure(text="Please Enter A Steam ID")
        return

    status_label.configure(
        text="Importing Steam Library...\nThis may take a few minutes."

    )

    #display loading bar
    loading_bar.pack(pady = 10, before = import_button)
    loading_bar.start()

    import_button.configure(state = 'disabled')
    saved_data_button.configure(state = 'disabled')

    results = queue.Queue()

   #status_label.update_idletasks()

    def worker():
            url = f"http://127.0.0.1:8000/steam/library/{steam_id}"
            
            try:
                response = httpx.get(url, timeout=300)
                if response.status_code == 200:
                    games = response.json()
        
                    game_count = games["game_count"]

                    results.put(('success', game_count))
        
                    #status_label.configure(text=f"Imported {game_count} games")
        
                    #open_saved_data()
                else:
                    print("FastAPI Error: ", response.status_code)
                    print("Response: ", response.text)
        
                    #status_label.configure(text="Failed to import Steam Library")
                    results.put(("error", "Failed to import Steam Library"))
        
            except httpx.TimeoutException as error:
                print(f"Request Timed Out: {type(error).__name__}: {error}")
                results.put(("error", "Steam Library import timed out"))
        
            except httpx.ConnectError as error:
                print(f"Connection Failed: {type(error).__name__}: {error}")
                results.put(("error", "Could not connect to GamerQ backend"))
        
            except httpx.RequestError as error:
                print(f"Request Error: {type(error).__name__}: {error}")
                results.put(("error", "An error occurred importing the library"))

    def check_results():
        try:
            result_type, result = results.get_nowait()
        except queue.Empty:
            status_label.after(100, check_results)
            return

        #hide the loading bar
        loading_bar.stop()
        loading_bar.pack_forget()

        if result_type == 'success':
            status_label.configure(text = f'Imported {result} games')

            #opening the main application
            open_saved_data()
        else:
            status_label.configure(text = result)

            #enable buttons if importing fails
            import_button.configure(state = 'normal')
            saved_data_button.configure(state = 'normal')

    #start the background threads
    threading.Thread(target = worker, daemon = True).start()

    #check for the import results
    status_label.after(100, check_results)


def ui_start():
    app = ctk.CTk()

    app.title("GamerQ")
    app.geometry("600x400")

    steam_id_label = ctk.CTkLabel(app, text="Steam ID")
    steam_id_label.pack(pady=(40, 5))

    steam_id_entry = ctk.CTkEntry(
        app, width=300, placeholder_text="Enter your Steam ID"
    )
    steam_id_entry.pack(pady=10)

    status_label = ctk.CTkLabel(app, text="")
    status_label.pack(pady=10)

    loading_bar = ctk.CTkProgressBar(
        app,
        width = 300,
        mode = 'intermediate'
    )

    loading_bar.pack_forget()

    import_button = ctk.CTkButton(
        app,
        text="Import Steam Library",
        command=lambda: import_games(
            steam_id_entry, 
            status_label,
            loading_bar,
            import_button,
            saved_data_button, 
            open_saved_data
    ),
)
    import_button.pack(pady=15)

    use_saved_data = []

    def open_saved_data():
        use_saved_data.append(True)
        app.quit()

    saved_data_button = ctk.CTkButton(
        app,
        text="Use Saved Data",
        fg_color="#eab308",
        hover_color="#ca8a04",
        text_color="black",
        command=open_saved_data,
    )
    saved_data_button.pack()

    app.mainloop()

    if use_saved_data:
        for job in app.tk.call("after", "info"):
            app.tk.call("after", "cancel", job)
        app.destroy()
        run_app()
