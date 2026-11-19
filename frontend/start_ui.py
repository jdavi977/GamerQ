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
    app.geometry("700x600")
    app.minsize(570, 570)
    app.configure(fg_color="#0D1421")

    use_saved_data = []

    def open_saved_data():
        use_saved_data.append(True)
        app.quit()

    app.grid_columnconfigure(0, weight=1)
    app.grid_rowconfigure(0, weight=1)
    app.grid_rowconfigure(1, weight=0)
    app.grid_rowconfigure(2, weight=1)

    main_frame = ctk.CTkFrame(
        app,
        fg_color="transparent"
    )
    main_frame.grid(
        row=1,
        column=0,
        padx=30
    )

    brand_name = ctk.CTkLabel(
        main_frame,
        text="GamerQ",
        font=ctk.CTkFont(size=36, weight="bold"),
        text_color="#F8FAFC"
    )
    brand_name.pack(pady=(0, 22))

    import_card = ctk.CTkFrame(
        main_frame,
        width=480,
        fg_color="#19263A",
        corner_radius=14,
        border_width=1,
        border_color="#2E4058"
    )
    import_card.pack(fill="x")

    # Welcome title
    title_label = ctk.CTkLabel(
        import_card,
        text="Welcome to GamerQ",
        font=ctk.CTkFont(size=23, weight="bold"),
        text_color="#F8FAFC"
    )
    title_label.pack(
        anchor="w",
        padx=30,
        pady=(26, 5)
    )

    # Welcome description
    description_label = ctk.CTkLabel(
        import_card,
        text="Connect your Steam library to get started.",
        font=ctk.CTkFont(size=13),
        text_color="#9AAAC0"
    )
    description_label.pack(
        anchor="w",
        padx=30,
        pady=(0, 24)
    )

    steam_id_label = ctk.CTkLabel(
        import_card,
        text="Steam ID",
        font=ctk.CTkFont(size=13, weight="bold"),
        text_color="#E2E8F0"
    )
    steam_id_label.pack(
        anchor="w",
        padx=30,
        pady=(0, 7)
    )

    steam_id_entry = ctk.CTkEntry(
        import_card,
        height=44,
        placeholder_text="Enter your SteamID64",
        fg_color="#101827",
        border_color="#3B4C65",
        border_width=1,
        text_color="#FFFFFF",
        corner_radius=8
    )
    steam_id_entry.pack(
        fill="x",
        padx=30
    )

    helper_label = ctk.CTkLabel(
        import_card,
        text="Your 17-digit Steam ID",
        font=ctk.CTkFont(size=12),
        text_color="#94A3B8"
    )
    helper_label.pack(
        anchor="w",
        padx=30,
        pady=(5, 18)
    )

    import_button = ctk.CTkButton(
        import_card,
        text="Import Steam Library",
        height=44,
        corner_radius=8,
        fg_color="#2563EB",
        hover_color="#1D4ED8",
        text_color="#FFFFFF",
        font=ctk.CTkFont(size=14, weight="bold"),
        command=lambda: import_games(
            steam_id_entry,
            status_label,
            loading_bar,
            import_button,
            saved_data_button,
            open_saved_data
        )
    )
    import_button.pack(
        fill="x",
        padx=30
    )

    status_label = ctk.CTkLabel(
        import_card,
        text="",
        height=24,
        font=ctk.CTkFont(size=12),
        text_color="#CBD5E1",
        wraplength=400
    )
    status_label.pack(
        fill="x",
        padx=30,
        pady=(6, 0)
    )

    progress_holder = ctk.CTkFrame(
        import_card,
        fg_color="transparent",
        height=22
    )
    progress_holder.pack(
        fill="x",
        padx=30
    )
    progress_holder.pack_propagate(False)

    loading_bar = ctk.CTkProgressBar(
        progress_holder,
        height=6,
        mode="indeterminate",
        progress_color="#60A5FA",
        fg_color="#334155",
        corner_radius=3
    )

    # Hidden until importing begins
    loading_bar.pack_forget()

    separator_frame = ctk.CTkFrame(
        import_card,
        fg_color="transparent"
    )
    separator_frame.pack(
        fill="x",
        padx=30,
        pady=(4, 12)
    )

    left_line = ctk.CTkFrame(
        separator_frame,
        height=1,
        fg_color="#3B4C65"
    )
    left_line.pack(
        side="left",
        fill="x",
        expand=True
    )

    or_label = ctk.CTkLabel(
        separator_frame,
        text="OR",
        font=ctk.CTkFont(size=11),
        text_color="#94A3B8"
    )
    or_label.pack(
        side="left",
        padx=12
    )

    right_line = ctk.CTkFrame(
        separator_frame,
        height=1,
        fg_color="#3B4C65"
    )
    right_line.pack(
        side="left",
        fill="x",
        expand=True
    )

    saved_data_button = ctk.CTkButton(
        import_card,
        text="Continue with Saved Data",
        height=42,
        corner_radius=8,
        fg_color="transparent",
        border_width=1,
        border_color="#52647E",
        hover_color="#293B55",
        text_color="#E2E8F0",
        font=ctk.CTkFont(size=13),
        command=open_saved_data
    )
    saved_data_button.pack(
        fill="x",
        padx=30
    )

    # Privacy reassurance
    privacy_label = ctk.CTkLabel(
        import_card,
        text="No Steam password required",
        font=ctk.CTkFont(size=12),
        text_color="#94A3B8"
    )
    privacy_label.pack(
        pady=(16, 24)
    )

    app.mainloop()

    if use_saved_data:
        for job in app.tk.call("after", "info"):
            app.tk.call("after", "cancel", job)
        app.destroy()
        run_app()
