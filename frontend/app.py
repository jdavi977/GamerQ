import tkinter as tk

import customtkinter as ctk

from frontend.components import reusable_elements, theme
from frontend.components.game_details import GameDetails
from frontend.components.home import HomePage
from frontend.components.library import LibraryPage

FONT = theme.FONT_FAMILY


def draw_avatar(canvas, width, height):
    canvas.delete("all")
    unit = min(width, height) / 32

    canvas.create_oval(
        unit,
        unit,
        31 * unit,
        31 * unit,
        outline=theme.TEXT_DIM,
        width=2 * unit,
    )
    canvas.create_oval(
        11 * unit,
        7 * unit,
        21 * unit,
        17 * unit,
        fill=theme.TEXT_DIM,
        outline="",
    )
    canvas.create_arc(
        7 * unit,
        19 * unit,
        25 * unit,
        35 * unit,
        start=0,
        extent=180,
        style="chord",
        fill=theme.TEXT_DIM,
        outline="",
    )


class GamerQApp(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=theme.BACKGROUND)
        self.title("GamerQ")
        self.geometry("1480x840")
        self.minsize(1300, 800)

        self.nav_bar()

        self.content = ctk.CTkFrame(
            self, fg_color="transparent", corner_radius=0
        )
        self.content.pack(fill="both", expand=True)
        self.current_page = None
        self.pages = {}

        self.show_home()

    # options are only passed to page_class the first time the page is made
    def show_page(self, name, page_class, **options):
        if self.current_page is not None:
            self.current_page.pack_forget()
        if name not in self.pages:
            self.pages[name] = page_class(self.content, **options)
        self.current_page = self.pages[name]
        self.current_page.pack(fill="both", expand=True)
        self.highlight_nav(name)

    def show_home(self):
        self.show_page("Home", HomePage, on_view_details=self.show_details)

    def show_library(self):
        self.show_page(
            "Library", LibraryPage, on_view_details=self.show_details
        )

    # called by a game card's View Details button
    def show_details(self, game):
        # the details page is made once, after that it switches to the
        # new game instead of being made again
        if "Details" in self.pages:
            self.pages["Details"].select_game(game)
        self.show_page("Details", GameDetails, game=game)

    def highlight_nav(self, nav_name):
        for name, button in self.nav_buttons.items():
            if name == nav_name:
                colour = theme.BLUE
            elif button.cget("command") is None:
                colour = theme.TEXT_FADED
            else:
                colour = theme.TEXT
            button.configure(text_color=colour)

    def nav_bar(self):
        bar = ctk.CTkFrame(
            self, height=70, corner_radius=0, fg_color=theme.PANEL
        )
        bar.pack(fill="x")
        bar.pack_propagate(False)

        ctk.CTkLabel(
            bar, text="Gamer", font=(FONT, 32), text_color=theme.TEXT, padx=0
        ).pack(side="left", padx=(30, 0))
        ctk.CTkLabel(
            bar,
            text="Q",
            font=(FONT, 32, "bold"),
            text_color=theme.BLUE,
            padx=0,
        ).pack(side="left", padx=(0, 60))

        self.nav_buttons = {}
        for text, command in [
            ("Home", self.show_home),
            ("Library", self.show_library),
            ("Browse", None),
        ]:
            button = ctk.CTkButton(
                bar,
                text=text,
                width=80,
                font=(FONT, 17),
                fg_color="transparent",
                hover_color=theme.CARD,
                command=command,
            )
            button.pack(side="left", padx=6)
            self.nav_buttons[text] = button

        ctk.CTkLabel(
            bar, text="Username", font=(FONT, 17), text_color=theme.TEXT
        ).pack(side="right", padx=(10, 30))
        avatar = ctk.CTkFrame(
            bar, width=34, height=34, corner_radius=0, fg_color=theme.PANEL
        )
        avatar.pack(side="right")
        avatar.pack_propagate(False)
        canvas = tk.Canvas(
            avatar, width=1, height=1, bg=theme.PANEL, highlightthickness=0
        )
        canvas.bind(
            "<Configure>",
            lambda event: draw_avatar(canvas, event.width, event.height),
        )
        canvas.pack(fill="both", expand=True)

        ctk.CTkEntry(
            bar,
            width=250,
            height=36,
            placeholder_text="🔍  Search games...",
            fg_color=theme.BACKGROUND,
            border_color=theme.PANEL_BORDER,
            border_width=1,
            font=(FONT, 14),
        ).pack(side="right", padx=(0, 160))

        line = ctk.CTkFrame(
            self, height=1, corner_radius=0, fg_color=theme.PANEL_BORDER
        )
        line.pack(fill="x")


def run_app():
    ctk.set_appearance_mode("dark")
    GamerQApp().mainloop()
    reusable_elements.stop_downloads()


if __name__ == "__main__":
    run_app()
