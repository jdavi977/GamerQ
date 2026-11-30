import tkinter as tk
from functools import partial

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageTk

from backend.json_storage import load_achievements, load_library
from backend.recommendation_system import recommend_games
from frontend.components import theme
from frontend.components.reusable_elements import (
    achievement_percentage,
    can_display,
    cover,
    cover_size,
    fit_title,
    GameCard,
    scaled,
)

DONUT_COLOURS = [
    "#3a1f8c",
    "#4f7cff",
    "#1530b8",
    "#8cc8ff",
    "#1e8fe8",
    "#6a2bc9",
]
BAR_COLOUR = "#1e8fe8"
BAR_HOVER_COLOUR = "#8cc8ff"
DONUT_GAME_COUNT = 6
DONUT_SUPERSAMPLE = 4
BAR_GENRE_COUNT = 8

FONT = theme.FONT_FAMILY

RECENTLY_PLAYED_COUNT = 3
RECOMMENDATION_COUNT = 4

RECENT_CARD_SCALE = 1.2
RECOMMENDATION_CARD_SCALE = 1.2


# This part makes a canvas that redraws itself when resized, I'm using
# tk.Canvas to make it.
def drawing_area(master, draw, background):
    canvas = tk.Canvas(
        master, width=1, height=1, bg=background, highlightthickness=0
    )
    canvas.bind(
        "<Configure>", lambda event: draw(canvas, event.width, event.height)
    )
    return canvas


# This part draws the playtime donut, I'm using Pillow to draw it big and
# shrink it, so the edges look smooth.
def draw_donut(canvas, width, height, slices):
    canvas.delete("all")
    total = sum(slices)
    if total == 0 or width < 2 or height < 2:
        return

    radius = min(width, height) * 0.45
    hole = radius * 0.6
    x, y = width / 2, height / 2

    k = DONUT_SUPERSAMPLE
    image = Image.new("RGB", (width * k, height * k), theme.PANEL)
    draw = ImageDraw.Draw(image)

    def circle(r):
        return ((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k)

    start = -90
    for i, (value, colour) in enumerate(zip(slices, DONUT_COLOURS)):
        extent = 360 * value / total
        overlap = 0.5 if i < len(slices) - 1 else 0
        draw.pieslice(
            circle(radius), start, start + extent + overlap, fill=colour
        )
        start += extent
    draw.ellipse(circle(hole), fill=theme.PANEL)

    photo = ImageTk.PhotoImage(image.resize((width, height), Image.LANCZOS))
    canvas.donut_image = photo
    canvas.create_image(0, 0, image=photo, anchor="nw")

    big = max(10, round(radius * 0.24))
    canvas.create_text(
        x,
        y - big * 0.35,
        text=f"{total:,} h",
        fill=theme.TEXT,
        font=(FONT, -big, "bold"),
    )
    canvas.create_text(
        x,
        y + big * 0.75,
        text=f"top {len(slices)} total",
        fill=theme.TEXT_DIM,
        font=(FONT, -max(8, round(big * 0.5))),
    )


# This part draws the most played bar chart, I'm using tk.Canvas to make it.
def draw_bars(canvas, width, height, values, on_hover=None):
    canvas.delete("all")
    if not values:
        return

    left, right, top, bottom = 40, width - 10, 10, height - 10
    lines = 6

    step = -(-max(values) // lines // 50) * 50
    if step == 0:
        step = 1

    for i in range(lines + 1):
        y = bottom - (bottom - top) * i / lines
        canvas.create_line(left, y, right, y, fill=theme.GRID_LINE)
        canvas.create_text(
            left - 8,
            y,
            text=str(step * i),
            anchor="e",
            fill=theme.TEXT_DIM,
            font=(FONT, 8),
        )

    slot = (right - left) / len(values)
    for i, value in enumerate(values):
        x = left + slot * i
        canvas.create_line(x, top, x, bottom, fill=theme.GRID_LINE)

        bar_top = bottom - (bottom - top) * value / (step * lines)
        canvas.create_rectangle(
            x + slot * 0.2,
            bar_top,
            x + slot * 0.8,
            bottom,
            fill=BAR_COLOUR,
            outline="",
            tags=("bar", f"bar{i}"),
        )
    canvas.create_line(right, top, right, bottom, fill=theme.GRID_LINE)

    if on_hover is None:
        return

    def hover(event):
        index = None
        if left <= event.x < right and top <= event.y <= bottom:
            index = int((event.x - left) // slot)
        canvas.itemconfigure("bar", fill=BAR_COLOUR)
        if index is not None:
            canvas.itemconfigure(f"bar{index}", fill=BAR_HOVER_COLOUR)
        on_hover(index)

    def leave(event):
        canvas.itemconfigure("bar", fill=BAR_COLOUR)
        on_hover(None)

    canvas.bind("<Motion>", hover)
    canvas.bind("<Leave>", leave)


def chart_heading(master, title):
    return ctk.CTkLabel(
        master,
        text=title,
        font=(FONT, 15, "bold"),
        text_color=theme.TEXT,
        anchor="w",
    )


# This part makes the colour key under the donut, I'm using CTkFrame and
# CTkLabel to make it.
def donut_legend(master, games):
    box = ctk.CTkFrame(master, fg_color="transparent")
    box.grid_columnconfigure((0, 1), weight=1, uniform="legend")
    name_font = (FONT, 12)
    for i, (game, colour) in enumerate(zip(games, DONUT_COLOURS)):
        entry = ctk.CTkFrame(box, fg_color="transparent")
        entry.grid(row=i // 2, column=i % 2, sticky="ew", pady=2)
        ctk.CTkFrame(
            entry, width=10, height=10, corner_radius=3, fg_color=colour
        ).pack(side="left", padx=(0, 6))
        ctk.CTkLabel(
            entry,
            text=fit_title(game.name, name_font, max_width=105, max_lines=1),
            font=name_font,
            text_color=theme.TEXT,
            height=18,
        ).pack(side="left")
        ctk.CTkLabel(
            entry,
            text=f"{game.playtime // 60:,} h",
            font=name_font,
            text_color=theme.TEXT_DIM,
            height=18,
        ).pack(side="right", padx=(4, 8))
    return box


# This part adds up the hours played in each genre, a game with more than
# one genre counts towards each of them.
def hours_by_genre(games, count):
    totals = {}
    for game in games:
        for genre in game.genres:
            totals[genre] = totals.get(genre, 0) + game.playtime
    top = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    return [(genre, minutes // 60) for genre, minutes in top[:count]]


# This part makes the dark boxes with blue titles, I'm using CTkFrame to
# make it.
def panel(master, title):
    box = ctk.CTkFrame(
        master,
        corner_radius=8,
        fg_color=theme.PANEL,
        border_width=1,
        border_color=theme.PANEL_BORDER,
    )
    ctk.CTkLabel(
        box, text=title, font=(FONT, 18, "bold"), text_color=theme.BLUE
    ).pack(anchor="w", padx=24, pady=(16, 6))
    return box


# This part picks the recently played games, I'm using last_played to
# sort them.
def recently_played(games, count):
    played = [game for game in games if game.last_played and can_display(game)]
    played.sort(key=lambda game: game.last_played, reverse=True)
    return played[:count]


# This part picks random games for the recommendations, I'm using
# random.sample to make it.
def placeholder_recommendations(games, exclude, count):
    excluded_ids = {game.app_id for game in exclude}
    eligible_ids = [
        game.app_id
        for game in games
        if can_display(game) and game.app_id not in excluded_ids
    ]

    recommendations = recommend_games(limit=count, eligible_ids=eligible_ids)

    return [item["game"] for item in recommendations]
    # return random.sample(pool, min(count, len(pool)))


# This part makes the small recommendation cards, I'm using CTkFrame and
# cover() to make it.
def recommendation_card(master, game):
    s = partial(scaled, factor=RECOMMENDATION_CARD_SCALE)
    width = s(128)
    radius = s(12)
    card = ctk.CTkFrame(
        master,
        width=width,
        height=s(118),
        corner_radius=radius,
        fg_color=theme.CARD,
        border_width=1,
        border_color=theme.CARD_BORDER,
    )
    card.pack_propagate(False)

    cover(card, cover_size(width - 2), game.cover_url, radius).pack(
        pady=(1, 0)
    )
    title_font = (FONT, s(13), "bold")
    ctk.CTkLabel(
        card,
        text=fit_title(game.name, title_font, max_width=s(100)),
        font=title_font,
        text_color=theme.TEXT,
        justify="left",
    ).pack(anchor="w", padx=s(14), pady=(s(8), 0))

    return card


# This part builds the whole home page, I'm using a CTkFrame grid with two
# columns to make it.
class HomePage(ctk.CTkFrame):
    def __init__(self, parent, on_view_details=None):
        super().__init__(parent, fg_color="transparent", corner_radius=0)

        # called with a game when its View Details button is clicked
        self.on_view_details = on_view_details

        self.games = games = load_library()
        self.achievements = load_achievements()
        self.recent_games = recently_played(games, RECENTLY_PLAYED_COUNT)
        self.recommended_games = placeholder_recommendations(
            games, self.recent_games, RECOMMENDATION_COUNT
        )

        most_played = sorted(games, key=lambda g: g.playtime, reverse=True)
        most_played = [game for game in most_played if game.playtime >= 60]
        self.donut_games = most_played[:DONUT_GAME_COUNT]
        self.donut_slices = [game.playtime // 60 for game in self.donut_games]
        self.genre_hours = hours_by_genre(games, BAR_GENRE_COUNT)
        self.bar_values = [hours for _, hours in self.genre_hours]

        self.create_widgets()

    def create_widgets(self):
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=(56, 38), pady=(40, 35))

        content.grid_columnconfigure(0, weight=2, uniform="column")
        content.grid_columnconfigure(1, weight=1, uniform="column")
        content.grid_rowconfigure((0, 1), weight=1)

        recent = panel(content, "RECENTLY PLAYED")
        recent.grid(row=0, column=0, sticky="nsew", padx=(0, 40), pady=(0, 24))
        cards = ctk.CTkFrame(recent, fg_color="transparent")
        cards.pack(fill="x", expand=True, padx=24, pady=(0, 20))
        for game in self.recent_games:
            percentage = achievement_percentage(self.achievements, game)
            GameCard(
                cards,
                game,
                percentage,
                RECENT_CARD_SCALE,
                on_view_details=self.on_view_details,
            ).pack(side="left", expand=True)

        recommended = panel(content, "RECOMMENDATIONS")
        recommended.grid(row=1, column=0, sticky="nsew", padx=(0, 40))
        row = ctk.CTkFrame(recommended, fg_color="transparent")
        row.pack(fill="x", expand=True, padx=24, pady=(0, 20))
        ctk.CTkButton(
            row,
            text="›",
            width=44,
            height=80,
            corner_radius=8,
            font=(FONT, 60),
            text_color=theme.TEXT_DIM,
            fg_color="transparent",
            hover_color=theme.CARD,
            command=self.show_more_recommendations,
        ).pack(side="right", padx=(10, 0))
        self.recommendation_list = ctk.CTkFrame(row, fg_color="transparent")
        self.recommendation_list.pack(side="left", fill="x", expand=True)
        self.show_recommendations()

        analytics = panel(content, "ANALYTICS")
        analytics.grid(row=0, column=1, rowspan=2, sticky="nsew")

        chart_heading(analytics, "Playtime share").pack(fill="x", padx=24)
        drawing_area(
            analytics,
            lambda canvas, width, height: draw_donut(
                canvas, width, height, self.donut_slices
            ),
            theme.PANEL,
        ).pack(fill="both", expand=True, padx=24, pady=(8, 8))
        donut_legend(analytics, self.donut_games).pack(fill="x", padx=24)

        chart_heading(analytics, "Hours by genre").pack(
            fill="x", padx=24, pady=(20, 0)
        )
        drawing_area(
            analytics,
            lambda canvas, width, height: draw_bars(
                canvas, width, height, self.bar_values, self.show_bar_info
            ),
            theme.PANEL,
        ).pack(fill="both", expand=True, padx=24, pady=(8, 4))
        self.bar_info = ctk.CTkLabel(
            analytics,
            text="",
            font=(FONT, 12),
            text_color=theme.TEXT_DIM,
            anchor="w",
        )
        self.bar_info.pack(fill="x", padx=24, pady=(0, 16))

    def show_bar_info(self, index):
        if index is None:
            self.bar_info.configure(text="")
            return
        genre, hours = self.genre_hours[index]
        self.bar_info.configure(
            text=f"#{index + 1}  {genre}  ·  {hours:,} h",
            text_color=theme.TEXT,
        )

    def show_recommendations(self):
        for card in self.recommendation_list.winfo_children():
            card.destroy()
        for game in self.recommended_games:
            recommendation_card(self.recommendation_list, game).pack(
                side="left", expand=True
            )

    def show_more_recommendations(self):
        shown = self.recent_games + self.recommended_games
        new_games = placeholder_recommendations(
            self.games, shown, RECOMMENDATION_COUNT
        )
        if len(new_games) < RECOMMENDATION_COUNT:
            new_games = placeholder_recommendations(
                self.games, self.recent_games, RECOMMENDATION_COUNT
            )
        self.recommended_games = new_games
        self.show_recommendations()
