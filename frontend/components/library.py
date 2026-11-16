import customtkinter as ctk

from backend.json_storage import load_achievements, load_library
from frontend.components import theme
from frontend.components.reusable_elements import (
    GameCard,
    achievement_percentage,
    can_display,
    scaled,
)

FONT = theme.FONT_FAMILY

# Every size inside a card is multiplied by this (1.0 = original design).
LIBRARY_CARD_SCALE = 1.2
CARD_GAP_X = 40  # space between cards, side to side
CARD_GAP_Y = 32  # space between rows
SIDE_PADDING = 56  # matches the home page's left edge


class LibraryPage(ctk.CTkFrame):
    """Every game in the collection, as a scrollable grid of cards.

    The number of cards per row follows the window width.
    """

    def __init__(self, parent, on_view_details=None):
        super().__init__(parent, fg_color="transparent", corner_radius=0)

        # called with a game when its View Details button is clicked
        self.on_view_details = on_view_details

        games = [game for game in load_library() if can_display(game)]
        self.games = sorted(games, key=lambda game: game.name.casefold())
        self.achievements = load_achievements()
        self.columns = 0

        self.create_widgets()

    def create_widgets(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=SIDE_PADDING, pady=(40, 20))
        ctk.CTkLabel(
            header,
            text="YOUR COLLECTION",
            font=(FONT, 15, "bold"),
            text_color=theme.BLUE,
            anchor="w",
        ).pack(fill="x")
        ctk.CTkLabel(
            header,
            text="Games Library",
            font=(FONT, 38, "bold"),
            text_color=theme.TEXT,
            anchor="w",
        ).pack(fill="x")

        self.grid_area = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=theme.CARD_BORDER,
            scrollbar_button_hover_color=theme.BLUE,
        )
        self.grid_area.pack(
            fill="both",
            expand=True,
            padx=(SIDE_PADDING - CARD_GAP_X // 2, 16),
            pady=(0, 20),
        )

        self.cards = [
            GameCard(
                self.grid_area,
                game,
                achievement_percentage(self.achievements, game),
                LIBRARY_CARD_SCALE,
                background=theme.BACKGROUND,
                on_view_details=self.on_view_details,
            )
            for game in self.games
        ]

        if not self.cards:
            ctk.CTkLabel(
                self.grid_area,
                text="No games found.\nImport your Steam library first.",
                font=(FONT, 16),
                text_color=theme.TEXT_FADED,
                justify="left",
            ).grid(row=0, column=0, padx=CARD_GAP_X // 2, sticky="w")

        # re-flow the grid whenever the page changes width
        self.bind("<Configure>", self.arrange_cards)

    def arrange_cards(self, event):
        card_width = scaled(185, LIBRARY_CARD_SCALE) + CARD_GAP_X
        scrollbar_room = 40
        available = event.width - SIDE_PADDING - scrollbar_room
        columns = max(1, available // card_width)
        if columns == self.columns:
            return

        for column in range(max(columns, self.columns)):
            weight = 1 if column < columns else 0
            self.grid_area.grid_columnconfigure(
                column, weight=weight, uniform="cards" if weight else ""
            )
        for index, card in enumerate(self.cards):
            card.grid(
                row=index // columns,
                column=index % columns,
                padx=CARD_GAP_X // 2,
                pady=(0, CARD_GAP_Y),
            )
        self.columns = columns
