import json
import tkinter as tk
from pathlib import Path

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).parents[2]
GAMES_FILE = ROOT / "data" / "games.json"
ASSETS = ROOT / "frontend" / "assets"

BACKGROUND = "#0a0c15"
PANEL = "#0d101c"
PANEL_BORDER = "#1c2131"
CARD = "#121a2c"
CARD_BORDER = "#2a3450"
BLUE = "#2f8cf0"
BUTTON_BLUE = "#3b82f6"
BUTTON_BLUE_HOVER = "#2f6fd6"
BUTTON_GRAY = "#374151"
BUTTON_GRAY_HOVER = "#4b5563"
TRACK = "#2a2d36"
GRID_LINE = "#1a2036"
TEXT = "#f1f3f7"
TEXT_DIM = "#9aa1ad"
TEXT_FADED = "#5b6270"
DONUT_COLOURS = [
    "#3a1f8c",
    "#4f7cff",
    "#1530b8",
    "#8cc8ff",
    "#1e8fe8",
    "#6a2bc9",
]
BAR_COLOUR = "#1e8fe8"

FONT = "Segoe UI"

GAME_TITLE = "Game Title"
GAME_GENRES = "Action • Sci-Fi"


def cover(master, size):
    path = ASSETS / "cover.png"
    if not path.exists():
        return ctk.CTkLabel(
            master,
            text="cover.png",
            width=size[0],
            height=size[1],
            fg_color=BUTTON_GRAY,
            text_color=TEXT_DIM,
        )

    width, height = size[0] * 2, size[1] * 2
    radius = 22
    image = ImageOps.fit(Image.open(path), (width, height)).convert("RGBA")
    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, width, height + radius), radius, fill=255
    )
    image.putalpha(mask)

    picture = ctk.CTkImage(image, size=size)
    return ctk.CTkLabel(master, image=picture, text="")


def drawing_area(master, draw, background):
    canvas = tk.Canvas(
        master, width=1, height=1, bg=background, highlightthickness=0
    )
    canvas.bind(
        "<Configure>", lambda event: draw(canvas, event.width, event.height)
    )
    return canvas


def draw_avatar(canvas, width, height):
    canvas.delete("all")
    unit = min(width, height) / 32

    canvas.create_oval(
        unit, unit, 31 * unit, 31 * unit, outline=TEXT_DIM, width=2 * unit
    )
    canvas.create_oval(
        11 * unit, 7 * unit, 21 * unit, 17 * unit, fill=TEXT_DIM, outline=""
    )
    canvas.create_arc(
        7 * unit,
        19 * unit,
        25 * unit,
        35 * unit,
        start=0,
        extent=180,
        style="chord",
        fill=TEXT_DIM,
        outline="",
    )


def draw_donut(canvas, width, height):
    canvas.delete("all")
    radius = min(width, height) * 0.4
    thickness = radius * 0.4
    middle = radius - thickness / 2
    x, y = width / 2, height / 2

    total = sum(donut_slices)
    start = 90
    for value, colour in zip(donut_slices, DONUT_COLOURS):
        extent = -360 * value / total
        canvas.create_arc(
            x - middle,
            y - middle,
            x + middle,
            y + middle,
            start=start,
            extent=extent,
            style="arc",
            outline=colour,
            width=thickness,
        )
        start += extent


def draw_bars(canvas, width, height):
    canvas.delete("all")
    left, right, top, bottom = 40, width - 10, 10, height - 10
    lines = 6

    step = -(-max(bar_values) // lines // 50) * 50
    if step == 0:
        step = 1

    for i in range(lines + 1):
        y = bottom - (bottom - top) * i / lines
        canvas.create_line(left, y, right, y, fill=GRID_LINE)
        canvas.create_text(
            left - 8,
            y,
            text=str(step * i),
            anchor="e",
            fill=TEXT_DIM,
            font=(FONT, 8),
        )

    slot = (right - left) / len(bar_values)
    for i, value in enumerate(bar_values):
        x = left + slot * i
        canvas.create_line(x, top, x, bottom, fill=GRID_LINE)

        bar_top = bottom - (bottom - top) * value / (step * lines)
        canvas.create_rectangle(
            x + slot * 0.2,
            bar_top,
            x + slot * 0.8,
            bottom,
            fill=BAR_COLOUR,
            outline="",
        )
    canvas.create_line(right, top, right, bottom, fill=GRID_LINE)


def nav_bar():
    bar = ctk.CTkFrame(window, height=70, corner_radius=0, fg_color=PANEL)
    bar.pack(fill="x")
    bar.pack_propagate(False)

    ctk.CTkLabel(
        bar, text="Gamer", font=(FONT, 32), text_color=TEXT, padx=0
    ).pack(side="left", padx=(30, 0))
    ctk.CTkLabel(
        bar, text="Q", font=(FONT, 32, "bold"), text_color=BLUE, padx=0
    ).pack(side="left", padx=(0, 60))

    for text, colour in [
        ("Home", BLUE),
        ("Library", TEXT),
        ("Browse", TEXT_FADED),
    ]:
        ctk.CTkButton(
            bar,
            text=text,
            width=80,
            font=(FONT, 17),
            text_color=colour,
            fg_color="transparent",
            hover_color=CARD,
        ).pack(side="left", padx=6)

    ctk.CTkLabel(bar, text="Username", font=(FONT, 17), text_color=TEXT).pack(
        side="right", padx=(10, 30)
    )
    avatar = ctk.CTkFrame(
        bar, width=34, height=34, corner_radius=0, fg_color=PANEL
    )
    avatar.pack(side="right")
    avatar.pack_propagate(False)
    drawing_area(avatar, draw_avatar, PANEL).pack(fill="both", expand=True)

    ctk.CTkEntry(
        bar,
        width=250,
        height=36,
        placeholder_text="🔍  Search games...",
        fg_color=BACKGROUND,
        border_color=PANEL_BORDER,
        border_width=1,
        font=(FONT, 14),
    ).pack(side="right", padx=(0, 160))

    line = ctk.CTkFrame(
        window, height=1, corner_radius=0, fg_color=PANEL_BORDER
    )
    line.pack(fill="x")


def panel(master, title):
    box = ctk.CTkFrame(
        master,
        corner_radius=8,
        fg_color=PANEL,
        border_width=1,
        border_color=PANEL_BORDER,
    )
    ctk.CTkLabel(
        box, text=title, font=(FONT, 18, "bold"), text_color=BLUE
    ).pack(anchor="w", padx=24, pady=(16, 6))
    return box


def recently_played_card(master, highlighted):
    column = ctk.CTkFrame(master, fg_color="transparent")

    card = ctk.CTkFrame(
        column,
        width=185,
        height=262,
        corner_radius=12,
        fg_color=CARD,
        border_width=1,
        border_color=CARD_BORDER,
    )
    card.pack()
    card.pack_propagate(False)

    cover(card, (183, 138)).pack(pady=(1, 0))
    ctk.CTkLabel(
        card, text=GAME_TITLE, font=(FONT, 18, "bold"), text_color=TEXT
    ).pack(anchor="w", padx=16, pady=(10, 0))
    ctk.CTkLabel(
        card, text=GAME_GENRES, font=(FONT, 11), text_color=TEXT_DIM, height=16
    ).pack(anchor="w", padx=16)
    ctk.CTkButton(
        card,
        text="View Details",
        height=36,
        corner_radius=8,
        font=(FONT, 13, "bold"),
        fg_color=BUTTON_BLUE if highlighted else BUTTON_GRAY,
        hover_color=BUTTON_BLUE_HOVER if highlighted else BUTTON_GRAY_HOVER,
    ).pack(fill="x", padx=16, pady=(12, 0))

    ctk.CTkLabel(
        column, text="Progress", font=(FONT, 17), text_color=TEXT
    ).pack(anchor="w", pady=(14, 4))
    progress = ctk.CTkProgressBar(
        column, width=180, height=3, progress_color=BLUE, fg_color=TRACK
    )
    progress.set(0.4)
    progress.pack(anchor="w")

    return column


def recommendation_card(master):
    card = ctk.CTkFrame(
        master,
        width=128,
        height=188,
        corner_radius=12,
        fg_color=CARD,
        border_width=1,
        border_color=CARD_BORDER,
    )
    card.pack_propagate(False)

    cover(card, (126, 110)).pack(pady=(1, 0))
    ctk.CTkLabel(
        card,
        text=GAME_TITLE,
        font=(FONT, 15, "bold"),
        text_color=TEXT,
        wraplength=90,
        justify="left",
    ).pack(anchor="w", padx=16, pady=(8, 0))
    ctk.CTkLabel(
        card, text=GAME_GENRES, font=(FONT, 11), text_color=TEXT_DIM, height=16
    ).pack(anchor="w", padx=16)

    return card


def home_page():
    content = ctk.CTkFrame(window, fg_color="transparent")
    content.pack(fill="both", expand=True, padx=(56, 38), pady=(40, 35))

    content.grid_columnconfigure(0, weight=2, uniform="column")
    content.grid_columnconfigure(1, weight=1, uniform="column")
    content.grid_rowconfigure((0, 1), weight=1)

    recent = panel(content, "RECENTLY PLAYED")
    recent.grid(row=0, column=0, sticky="nsew", padx=(0, 40), pady=(0, 24))
    cards = ctk.CTkFrame(recent, fg_color="transparent")
    cards.pack(fill="x", padx=40, pady=(0, 20))
    for i in range(3):
        recently_played_card(cards, highlighted=i == 0).pack(
            side="left", expand=True
        )

    recommended = panel(content, "RECOMMENDATIONS")
    recommended.grid(row=1, column=0, sticky="nsew", padx=(0, 40))
    cards = ctk.CTkFrame(recommended, fg_color="transparent")
    cards.pack(fill="x", padx=40, pady=(0, 20))
    for _ in range(4):
        recommendation_card(cards).pack(side="left", expand=True)
    ctk.CTkLabel(cards, text="›", font=(FONT, 60), text_color=TEXT_DIM).pack(
        side="left", padx=(10, 0)
    )

    analytics = panel(content, "ANALYTICS")
    analytics.grid(row=0, column=1, rowspan=2, sticky="nsew")
    drawing_area(analytics, draw_donut, PANEL).pack(
        fill="both", expand=True, padx=2
    )
    drawing_area(analytics, draw_bars, PANEL).pack(
        fill="both", expand=True, padx=24, pady=(10, 40)
    )


games = json.loads(GAMES_FILE.read_text(encoding="utf-8"))
hours = sorted((game["playtime"] // 60 for game in games), reverse=True)

donut_slices = hours[:6]
bar_values = hours[:8]


ctk.set_appearance_mode("dark")

window = ctk.CTk(fg_color=BACKGROUND)
window.title("GamerQ")
window.geometry("1480x840")
window.minsize(1300, 800)

nav_bar()
home_page()

window.mainloop()
