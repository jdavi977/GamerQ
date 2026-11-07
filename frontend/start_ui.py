import customtkinter as ctk
import httpx

from frontend.app import run_app


def import_games(steam_id_entry, status_label):
    steam_id = steam_id_entry.get().strip()

    if not steam_id:
        status_label.configure(text="Please Enter A Steam ID")
        return

    status_label.configure(text="Importing Steam Library...")

    url = f"http://127.0.0.1:8000/steam/library/{steam_id}"

    try:
        response = httpx.get(url, timeout=120)
        if response.status_code == 200:
            games = response.json()

            status_label.configure(text=f"Imported {len(games)} games")
            print("They been imported")
        else:
            print("FastAPI Error: ", response.status_code)
            print("Response: ", response.text)

            status_label.configure(text="Failed to import Steam Library")
    except httpx.RequestError as error:
        print("Connection Error: ", error)

        status_label.configure(text="Could not connect to the GamerQ backend")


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

    import_button = ctk.CTkButton(
        app,
        text="Import Steam Library",
        command=lambda: import_games(steam_id_entry, status_label),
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
