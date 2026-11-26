import queue
import tkinter as tk
import tkinter.font as tkfont
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from io import BytesIO

import customtkinter as ctk
import httpx
from PIL import Image, ImageDraw, ImageOps, ImageTk

from backend.completion_classifier import calc_achievement_progress
from frontend.components import theme

FONT = theme.FONT_FAMILY
TITLE_MAX_LINES = 2

STEAM_COVER_RATIO = 460 / 215


# This is used for making a size bigger or smaller.
# You can use it like: scaled(185, 1.2)  ->  222
def scaled(value, factor):
    return round(value * factor)


# This is used for getting a cover's size in Steam's banner shape.
# You can use it like: cover_size(220)  ->  (220, 103)
def cover_size(width):
    return (width, round(width / STEAM_COVER_RATIO))


# This is used for checking a game has a cover and a description.
# You can use it like: if can_display(game): ...
def can_display(game):
    return bool(game.cover_url and game.description)


# This is used for getting the % of achievements earned (None if it has
# none). You can use it like:
# achievement_percentage(load_achievements(), game)
def achievement_percentage(all_achievements, game):
    achievements = all_achievements.get(str(game.app_id), [])
    if not achievements:
        return None
    return calc_achievement_progress(achievements)["percentage"]


# This is used for splitting text into lines that fit a width.
# You can use it like: wrap_lines("Some long name", font.measure, 150)
def wrap_lines(text, measure, max_width):
    lines, current = [], ""
    for word in text.split():
        candidate = f"{current} {word}" if current else word
        if measure(candidate) <= max_width:
            current = candidate
            continue
        if current:
            lines.append(current)
        current = word
        while measure(current) > max_width:
            cut = len(current) - 1
            while cut > 1 and measure(current[:cut]) > max_width:
                cut -= 1
            lines.append(current[:cut])
            current = current[cut:]
    if current:
        lines.append(current)
    return lines


# This is used for getting a Tk font the same size customtkinter draws.
# You can use it like: pixel_font(("Segoe UI", 16, "bold")).measure("Hi")
@lru_cache(maxsize=None)
def pixel_font(font):
    family, size, *style = font
    return tkfont.Font(font=(family, -abs(size), *style))


# This is used for making a title fit, with "…" if it's too long.
# You can use it like:
# fit_title(game.name, ("Segoe UI", 16, "bold"), max_width=150)
def fit_title(text, font, max_width, max_lines=TITLE_MAX_LINES):
    measure = pixel_font(font).measure
    lines = wrap_lines(text, measure, max_width)
    if len(lines) <= max_lines:
        return "\n".join(lines)

    lines = lines[:max_lines]
    last = lines[-1]
    while last and measure(last + "…") > max_width:
        last = last[:-1]
    lines[-1] = last.rstrip() + "…"
    return "\n".join(lines)


_image_cache = {}

_downloads = ThreadPoolExecutor(max_workers=8, thread_name_prefix="cover")
_finished = queue.Queue()
_waiting = 0
POLL_MS = 30


# This is used for downloading an image (each one is only downloaded once).
# You can use it like: image = download_image(game.cover_url)
def download_image(url):
    if url in _image_cache:
        return _image_cache[url]
    try:
        response = httpx.get(url, timeout=10)
        response.raise_for_status()
        image = Image.open(BytesIO(response.content))
        image.load()
    except (httpx.HTTPError, OSError):
        return None
    _image_cache[url] = image
    return image


# This is used for shaping a cover to fit the rounded top of a card.
# You can use it like: _card_top_image(image, (220, 103), 14, theme.PANEL)
def _card_top_image(image, size, corner_radius, background):
    scale = 2
    width, height = size[0] * scale, size[1] * scale
    border = scale
    outer = corner_radius * scale
    inner = outer - border

    if image is None:
        image = Image.new("RGB", (width, height), theme.BUTTON_GRAY)
    image = ImageOps.fit(image.convert("RGB"), (width, height))

    result = Image.new("RGB", (width, height), background)
    ImageDraw.Draw(result).rounded_rectangle(
        (-border, -border, width + border - 1, height + outer),
        outer,
        fill=theme.CARD_BORDER,
    )
    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, width - 1, height + inner), inner, fill=255
    )
    result.paste(image, (0, 0), mask)
    return result


# This is used for the grey box shown before a cover() loads.
# You can use it like: _placeholder((220, 103), 14, theme.PANEL)
@lru_cache(maxsize=None)
def _placeholder(size, corner_radius, background):
    picture = _card_top_image(None, size, corner_radius, background)
    return ctk.CTkImage(picture, size=size)


# This is used for downloading and shaping a cover in the background.
# You can use it like:
# _downloads.submit(_download_and_prepare, url, (220, 103), 14, theme.PANEL)
def _download_and_prepare(url, size, corner_radius, background):
    image = download_image(url)
    if image is None:
        return None
    return _card_top_image(image, size, corner_radius, background)


# This is used for putting downloaded covers on screen.
# You can use it like: window.after(POLL_MS, _apply_finished, window)
def _apply_finished(window):
    global _waiting
    while True:
        try:
            widget, on_ready, future = _finished.get_nowait()
        except queue.Empty:
            break
        _waiting -= 1
        picture = None if future.cancelled() else future.result()
        try:
            if picture is not None and widget.winfo_exists():
                on_ready(picture)
        except tk.TclError:
            pass
    if _waiting > 0:
        window.after(POLL_MS, _apply_finished, window)


# This is used for loading a cover in the background, then calling on_ready.
# You can use it like:
# request_cover(label, url, (220, 103), 14, theme.PANEL, show_picture)
def request_cover(widget, url, size, corner_radius, background, on_ready):
    global _waiting
    if url in _image_cache:
        on_ready(
            _card_top_image(_image_cache[url], size, corner_radius, background)
        )
        return

    future = _downloads.submit(
        _download_and_prepare, url, size, corner_radius, background
    )
    future.add_done_callback(lambda f: _finished.put((widget, on_ready, f)))
    if _waiting == 0:
        window = widget.winfo_toplevel()
        window.after(POLL_MS, _apply_finished, window)
    _waiting += 1


# This is used for a cover image at the top of a card.
# You can use it like: cover(card, (220, 103), game.cover_url, 14).pack()
def cover(master, size, url, corner_radius, background=theme.PANEL):
    label = ctk.CTkLabel(
        master, text="", image=_placeholder(size, corner_radius, background)
    )
    if url:
        request_cover(
            label,
            url,
            size,
            corner_radius,
            background,
            lambda picture: label.configure(
                image=ctk.CTkImage(picture, size=size)
            ),
        )
    return label


# This is used for cancelling cover downloads when the app closes.
# You can use it like: stop_downloads()
def stop_downloads():
    _downloads.shutdown(wait=False, cancel_futures=True)


# This is used for drawing a smooth rounded box as an image.
# You can use it like: _rounded_box(200, 40, 8, theme.BUTTON_GRAY, theme.CARD)
@lru_cache(maxsize=None)
def _rounded_box(width, height, radius, fill, background, outline=None):
    k = 2
    picture = Image.new("RGB", (width * k, height * k), background)
    ImageDraw.Draw(picture).rounded_rectangle(
        (0, 0, width * k - 1, height * k - 1),
        radius * k,
        fill=fill,
        outline=outline,
        width=k if outline else 0,
    )
    return ImageTk.PhotoImage(picture.resize((width, height), Image.LANCZOS))


# This is used for the grey box shown before a GameCard's cover loads.
# You can use it like: _placeholder_photo((220, 103), 14, theme.PANEL)
@lru_cache(maxsize=None)
def _placeholder_photo(size, corner_radius, background):
    picture = _card_top_image(None, size, corner_radius, background)
    return ImageTk.PhotoImage(picture.resize(size, Image.LANCZOS))


# This is used for a game card: cover, title, View Details and progress.
# You can use it like: GameCard(parent, game, 40.0, scale=1.2).pack()
class GameCard(tk.Canvas):
    def __init__(
        self,
        master,
        game,
        percentage,
        scale=1.0,
        background=theme.PANEL,
        on_view_details=None,
    ):
        dpi = ctk.ScalingTracker.get_widget_scaling(master)

        def px(value):
            return round(value * scale * dpi)

        width, card_height, radius = px(185), px(206), px(12)
        border = max(1, round(dpi))
        progress_font = (FONT, -px(17))
        line = pixel_font((FONT, px(17))).metrics("linespace")
        label_height = max(round(28 * dpi), line)
        progress_y = card_height + px(14)
        bar_y = progress_y + label_height + px(4)
        bar_height = max(1, round(3 * dpi))

        super().__init__(
            master,
            width=width,
            height=bar_y + bar_height,
            bg=background,
            highlightthickness=0,
        )
        self.game = game
        self.on_view_details = on_view_details

        self.create_image(
            0,
            0,
            anchor="nw",
            image=_rounded_box(
                width,
                card_height,
                radius,
                theme.CARD,
                background,
                theme.CARD_BORDER,
            ),
        )

        cover_width = width - 2 * border
        cover_px = (cover_width, round(cover_width / STEAM_COVER_RATIO))
        self.cover_item = self.create_image(
            border,
            border,
            anchor="nw",
            image=_placeholder_photo(cover_px, radius, background),
        )
        if game.cover_url:
            request_cover(
                self,
                game.cover_url,
                cover_px,
                radius,
                background,
                lambda picture: self.itemconfigure(
                    self.cover_item, image=self._to_photo(picture, cover_px)
                ),
            )

        title_font = (FONT, px(16), "bold")
        self.create_text(
            px(16),
            border + cover_px[1] + px(10),
            anchor="nw",
            text=fit_title(game.name, title_font, max_width=px(153)),
            font=(FONT, -px(16), "bold"),
            fill=theme.TEXT,
        )

        left, right = px(16), width - px(16)
        bottom = card_height - px(16)
        top = bottom - px(36)
        size = (right - left, bottom - top)
        self.button_images = {
            hover: _rounded_box(*size, px(8), colour, theme.CARD)
            for hover, colour in [
                (False, theme.BUTTON_GRAY),
                (True, theme.BUTTON_GRAY_HOVER),
            ]
        }
        self.button = self.create_image(
            left,
            top,
            anchor="nw",
            image=self.button_images[False],
            tags="button",
        )
        self.create_text(
            (left + right) / 2,
            (top + bottom) / 2,
            text="View Details",
            font=(FONT, -px(13), "bold"),
            fill=theme.TEXT,
            tags="button",
        )
        self.tag_bind("button", "<Enter>", lambda e: self._hover(True))
        self.tag_bind("button", "<Leave>", lambda e: self._hover(False))
        self.tag_bind("button", "<Button-1>", self._clicked)

        if percentage is None:
            progress_text = "No achievements"
        else:
            progress_text = f"Progress  {percentage:.0f}%"
        self.create_text(
            0,
            progress_y + label_height / 2,
            anchor="w",
            text=progress_text,
            font=progress_font,
            fill=theme.TEXT,
        )
        bar_width = width - round(5 * dpi)
        self.create_rectangle(
            0,
            bar_y,
            bar_width,
            bar_y + bar_height,
            fill=theme.TRACK,
            outline="",
        )
        filled = round(bar_width * (percentage or 0) / 100)
        if filled:
            self.create_rectangle(
                0,
                bar_y,
                filled,
                bar_y + bar_height,
                fill=theme.BLUE,
                outline="",
            )

    # This is used for turning a cover into an image the card can show.
    # You can use it like: self._to_photo(picture, (220, 103))
    def _to_photo(self, picture, size):
        self.cover_photo = ImageTk.PhotoImage(
            picture.resize(size, Image.LANCZOS)
        )
        return self.cover_photo

    # This is used for making the button lighter while the mouse is on it.
    # You can use it like: self._hover(True)
    def _hover(self, hovering):
        self.itemconfigure(self.button, image=self.button_images[hovering])

    # This is used for calling on_view_details when the button is clicked.
    # You can use it like: self.tag_bind("button", "<Button-1>", self._clicked)
    def _clicked(self, event):
        if self.on_view_details is not None:
            self.on_view_details(self.game)
