import customtkinter as ctk

from backend.completion_classifier import load_completion_status
from backend.json_storage import load_achievements, load_library
from backend.library_filter import sort_games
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

SORT_OPTIONS = ["Title", "Playtime", "Completion Percent"]


class LibraryPage(ctk.CTkFrame):
    """Every game in the collection, as a scrollable grid of cards.

    The number of cards per row follows the window width.
    """

    def __init__(self, parent, on_view_details=None):
        super().__init__(parent, fg_color="transparent", corner_radius=0)

        # called with a game when its View Details button is clicked
        self.on_view_details = on_view_details

        games = [game for game in load_library() if can_display(game)]
        self.achievements = load_achievements()
        self.completion_data = load_completion_status()
        self.sort_by = "Title"
        self.descending = False
        self.games = sort_games(games, self.sort_by, self.descending)
        self.columns = 0
        self.width = 0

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
        title_row = ctk.CTkFrame(header, fg_color="transparent")
        title_row.pack(fill="x")
        ctk.CTkLabel(
            title_row,
            text="Games Library",
            font=(FONT, 38, "bold"),
            text_color=theme.TEXT,
            anchor="w",
        ).pack(side="left")

        # This part makes the sort controls, the button flips the order.
        self.order_button = ctk.CTkButton(
            title_row,
            text=self.order_text(),
            width=110,
            font=(FONT, 13),
            fg_color=theme.BUTTON_GRAY,
            hover_color=theme.BUTTON_GRAY_HOVER,
            command=self.flip_order,
        )
        self.order_button.pack(side="right", padx=(8, 0))
        self.sort_menu = ctk.CTkOptionMenu(
            title_row,
            values=SORT_OPTIONS,
            width=170,
            font=(FONT, 13),
            command=self.change_sort,
        )
        self.sort_menu.set(self.sort_by)
        self.sort_menu.pack(side="right")
        ctk.CTkLabel(
            title_row,
            text="Sort by",
            font=(FONT, 13),
            text_color=theme.TEXT_DIM,
        ).pack(side="right", padx=(0, 8))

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

        self.cards_by_id = {
            game.app_id: GameCard(
                self.grid_area,
                game,
                achievement_percentage(self.achievements, game),
                LIBRARY_CARD_SCALE,
                background=theme.BACKGROUND,
                on_view_details=self.on_view_details,
            )
            for game in self.games
        }
        self.cards = [self.cards_by_id[game.app_id] for game in self.games]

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

    # Title starts A to Z, playtime and completion start highest first.
    def change_sort(self, sort_by):
        self.sort_by = sort_by
        self.descending = sort_by != "Title"
        self.apply_sort()

    def flip_order(self):
        self.descending = not self.descending
        self.apply_sort()

    def order_text(self):
        if self.sort_by == "Title":
            return "Z → A" if self.descending else "A → Z"
        return "High → Low" if self.descending else "Low → High"

    # This part re-orders the cards that already exist instead of making
    # new ones, so sorting stays fast.
    def apply_sort(self):
        self.order_button.configure(text=self.order_text())
        self.games = sort_games(
            self.games, self.sort_by, self.descending, self.completion_data
        )
        self.cards = [self.cards_by_id[game.app_id] for game in self.games]
        self.place_cards(force=True)
        self.grid_area._parent_canvas.yview_moveto(0)

    def arrange_cards(self, event):
        self.width = event.width
        self.place_cards()

    def place_cards(self, force=False):
        if not self.width:
            return
        card_width = scaled(185, LIBRARY_CARD_SCALE) + CARD_GAP_X
        scrollbar_room = 40
        available = self.width - SIDE_PADDING - scrollbar_room
        columns = max(1, available // card_width)
        if columns == self.columns and not force:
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
