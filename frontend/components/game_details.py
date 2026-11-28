from datetime import datetime
from html import unescape
from io import BytesIO

import customtkinter as ctk
import httpx
from PIL import Image

from backend import completion_classifier
from backend.json_storage import load_game_achievements, load_library

from . import theme


class GameDetails(ctk.CTkFrame):
    def __init__(self, parent, game=None, achievements=None):

        # initialize the frame with a specific background color and
        # corner radius
        super().__init__(parent, fg_color=theme.BACKGROUND, corner_radius=10)

        # load every game in the saved library for the sidebar
        self.games = load_library()

        # store the selected game
        self.game = game

        # use the achievements that were given, otherwise load the
        # selected game's achievements from the backend
        if achievements is not None:
            self.achievements = achievements
        elif game is not None:
            self.achievements = load_game_achievements(game.app_id)
        else:
            self.achievements = []

        self._resize_job = None
        # call function to create the widgets for displaying game details
        self.create_widgets()

    def create_widgets(self):
        self.create_sidebar()
        self.create_details()

    # ______________________________ SIDEBAR ________________________________

    def create_sidebar(self):

        # create sidebar
        self.sidebar_frame = ctk.CTkFrame(
            self, width=220, fg_color=theme.PANEL, corner_radius=0
        )
        self.sidebar_frame.pack(side="left", fill="y")
        self.sidebar_frame.pack_propagate(False)

        # add label to the sidebar for the user's collection
        self.collection_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="YOUR COLLECTION",
            font=(theme.FONT_FAMILY, 20, "bold"),
            text_color=theme.TEXT,
        )
        self.collection_label.pack(fill="x", padx=20, pady=(20, 10))

        # container for games in the user's collection
        self.collection_list = ctk.CTkScrollableFrame(
            self.sidebar_frame,
            fg_color="transparent",
            scrollbar_button_color=theme.CARD_BORDER,
            scrollbar_button_hover_color=theme.BLUE,
        )

        self.collection_list._scrollbar.configure(width=8)

        self.collection_list.pack(fill="both", expand=True, padx=10, pady=10)

        # store buttons so their colours can be updated
        self.game_buttons = {}

        # tell the user what to do if the library has not been imported
        if not self.games:
            self.empty_library_label = ctk.CTkLabel(
                self.collection_list,
                text="No games found.\nImport your Steam library first.",
                font=(theme.FONT_FAMILY, 14),
                text_color=theme.TEXT_FADED,
                justify="left",
            )
            self.empty_library_label.pack(padx=10, pady=10)

        # add a button for each game in the library, sorted by name
        for game in sorted(self.games, key=lambda g: g.name.lower()):
            # the selected game is shown in blue
            selected = self.game and game.app_id == self.game.app_id

            button = ctk.CTkButton(
                self.collection_list,
                text=short_name(game.name),
                font=(theme.FONT_FAMILY, 14),
                fg_color="transparent",
                hover_color=theme.CARD,
                text_color=theme.BLUE if selected else theme.TEXT_DIM,
                anchor="w",
                command=lambda g=game: self.select_game(g),
            )
            button.pack(fill="x", pady=3)

            self.game_buttons[game.app_id] = button

    # ______________________________ DETAILS ________________________________

    def create_details(self):
        previous_container = getattr(self, "details_container", None)
        if previous_container is not None:
            previous_container.destroy()

        # ___________________________ DETAILS CONTAINER _____________________
        self.details_container = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=10,
            scrollbar_button_color=theme.CARD_BORDER,
            scrollbar_button_hover_color=theme.BLUE,
        )

        self.details_container._scrollbar.configure(width=8)

        # position container on the page
        self.details_container.pack(
            fill="both", side="left", expand=True, padx=20, pady=20
        )

        # ___________________________ GAME INFO/COVER FRAME _________________
        self.game_info_frame = ctk.CTkFrame(
            self.details_container, fg_color="transparent", corner_radius=10
        )

        # put this container at the top of the details container so that
        # achievements can be displayed below it
        self.game_info_frame.pack(fill="x", pady=(20, 20))

        # split the width 45/55 between cover and text instead
        # of using fixed pixel sizes
        self.game_info_frame.grid_columnconfigure(0, weight=45, uniform="info")
        self.game_info_frame.grid_columnconfigure(1, weight=55, uniform="info")

        # resize when this frame's width changes
        self.game_info_frame.bind("<Configure>", self.on_info_resize)

        # ___________________________ GAME INFO: COVER FRAME ________________
        self.game_cover_frame = ctk.CTkFrame(
            self.game_info_frame,
            fg_color="transparent",
            corner_radius=10,
        )

        # put game cover in the first column of the game info frame
        self.game_cover_frame.grid(
            row=0, column=0, padx=20, pady=20, sticky="nw"
        )

        # ___________________________ GAME INFO: DETAILS FRAME ______________

        # create a frame for the game details
        self.game_details_frame = ctk.CTkFrame(
            self.game_info_frame, fg_color="transparent", corner_radius=10
        )

        # put game details in the second column of the game info frame
        self.game_details_frame.grid(
            row=0, column=1, padx=(20, 20), pady=(20, 20), sticky="nsew"
        )

        # ___________________________ ACHIEVEMENTS FRAME ____________________
        self.achievements_frame = ctk.CTkFrame(
            self.details_container,
            fg_color="#06080e",
            border_color=theme.PANEL_BORDER,
            border_width=1,
            corner_radius=10,
        )

        # sets achivement frame to 400 pixels
        self.achievements_frame.configure(height=400)

        # put achievements frame below the game info frame
        self.achievements_frame.pack(
            fill="x", expand=False, padx=20, pady=(0, 20)
        )

        self.achievements_frame.pack_propagate(False)

        # ACHIEVEMENTS LABEL
        self.achievements_label = ctk.CTkLabel(
            self.achievements_frame,
            text="Achievements",
            font=(theme.FONT_FAMILY, 20, "bold"),
            text_color=theme.TEXT_DIM,
        )

        # put label at the top left of the achievements frame
        self.achievements_label.pack(anchor="w", padx=20, pady=15)

        # create a scrollable container for achievement cards
        self.achievements_list = ctk.CTkScrollableFrame(
            self.achievements_frame,
            fg_color="transparent",
            scrollbar_button_color=theme.CARD_BORDER,
            scrollbar_button_hover_color=theme.BLUE,
        )

        self.achievements_list._scrollbar.configure(width=8)

        self.achievements_list.pack(
            fill="both", expand=True, padx=15, pady=(0, 15)
        )

        # ___________________ Check if a game is provided ___________________

        # fill in the page with the selected game's data
        self.show_achievements()

        if self.game:
            self.show_cover()
            self.show_info()

        # if no game is provided, display a message indicating that no
        # game is selected
        else:
            self.title_label = ctk.CTkLabel(
                self.game_details_frame,
                text="No game selected",
                font=(theme.FONT_FAMILY, 26, "bold"),
                text_color=theme.TEXT,
            )
            self.title_label.pack(anchor="w", pady=(10, 5))

    # ______________________________ SELECT GAME ____________________________

    def select_game(self, game):

        # load the new game's achievements from the backend first, so
        # nothing on the page changes if the loading fails
        achievements = load_game_achievements(game.app_id)

        # change the old game's button back to the normal colour
        if self.game and self.game.app_id in self.game_buttons:
            self.game_buttons[self.game.app_id].configure(
                text_color=theme.TEXT_DIM
            )

        # show the new game's button in blue
        self.game_buttons[game.app_id].configure(text_color=theme.BLUE)

        # store the new game and its achievements
        self.game = game
        self.achievements = achievements

        # cancel any pending resize so it doesn't touch destroyed widgets
        if self._resize_job:
            self.after_cancel(self._resize_job)
            self._resize_job = None

        # rebuild the details side of the page for the new game
        self.create_details()

    # ______________________________ COVER __________________________________

    def show_cover(self):

        # download the cover image saved by the backend
        picture = get_cover(self.game)

        if picture is not None:
            self.cover_label = ctk.CTkLabel(
                self.game_cover_frame, image=picture, text=""
            )

        # if there is no cover, display a message instead
        else:
            self.cover_label = ctk.CTkLabel(
                self.game_cover_frame,
                text="No cover available",
                font=(theme.FONT_FAMILY, 16),
                text_color=theme.TEXT_FADED,
            )

        # put the cover in the middle of the cover frame
        self.cover_label.pack(fill="both", expand=True)

    # ______________________________ RESIZE CONTENT ___________________________
    def on_info_resize(self, event):

        # only resize once the window has stopped changing for 50 ms
        if self._resize_job:
            self.after_cancel(self._resize_job)

        self._resize_job = self.after(
            50, lambda w=event.width: self.apply_resize(w)
        )

    def apply_resize(self, frame_width):
        self._resize_job = None

        # event.width is in real screen pixels, but CustomTkinter scales
        # image sizes, wraplengths and padding by the display scaling,
        # so convert back to CustomTkinter's units first
        scale = self._get_widget_scaling()
        frame_width = frame_width / scale

        # 4 x padx=20 from the grid, so 80 pixels of padding in total
        usable = frame_width - 80
        cover_width = max(150, int(usable * 0.45))
        text_width = max(150, usable - cover_width - 10)

        # update text wrapping (skip widgets that no longer exist)
        for name in ("title_label", "description_label"):
            label = getattr(self, name, None)
            if label is not None and label.winfo_exists():
                label.configure(wraplength=text_width)

        # update the cover image
        cover = getattr(self, "cover_label", None)
        if self.game and cover is not None and cover.winfo_exists():
            picture = get_cover(self.game, width=cover_width)

            if picture is not None:
                cover.configure(image=picture)
                cover.image = picture

    # ______________________________ GAME INFO ______________________________

    def show_info(self):

        # calculate the achievement progress
        result = completion_classifier.process_game_completion(
            self.game.app_id, self.achievements
        )
        completion_classifier.save_completion_result(result)

        # get_status() prioritizes any frontend manual override
        status_info = completion_classifier.get_status(self.game.app_id)
        completion_status = status_info["completion_status"]
        is_manual = status_info["is_manual"]

        # the store text can contain codes like &quot; so convert them
        description = unescape(self.game.description or "")

        # TITLE LABEL
        self.title_label = ctk.CTkLabel(
            self.game_details_frame,
            text=self.game.name,
            font=(theme.FONT_FAMILY, 36, "bold"),
            text_color=theme.TEXT,
            wraplength=300,
            justify="left",
        )
        self.title_label.pack(anchor="w", pady=(10, 5))

        # GAME DESCRIPTION
        self.description_label = ctk.CTkLabel(
            self.game_details_frame,
            text=description or "No description available.",
            font=(theme.FONT_FAMILY, 16),
            text_color=theme.TEXT_FADED,
            wraplength=300,
            justify="left",
        )
        self.description_label.pack(anchor="w", pady=(20, 20))

        # ___________________________ GAME STATISTICS _______________________

        # horizontal line to separate game description from statistics
        self.stats_top_line = ctk.CTkFrame(
            self.game_details_frame,
            height=2,
            fg_color=theme.CARD_BORDER,
            corner_radius=0,
        )
        self.stats_top_line.pack(fill="x", pady=(10, 15))

        self.game_stats_frame = ctk.CTkFrame(
            self.game_details_frame, fg_color="transparent"
        )

        # put statistics beneath description
        self.game_stats_frame.pack(fill="x", pady=0)

        # ___________________________ STATISTICS: PLAYTIME __________________

        # PLAYTIME LABEL
        self.playtime_label = ctk.CTkLabel(
            self.game_stats_frame,
            text="PLAYTIME",
            font=(theme.FONT_FAMILY, 16, "bold"),
            text_color=theme.TEXT_DIM,
        )

        # position playtime label above the playtime hours
        self.playtime_label.grid(row=0, column=0, sticky="w", pady=(0, 5))

        # PLAYTIME HOURS
        self.playtime_hours = ctk.CTkLabel(
            self.game_stats_frame,
            text=format_hours(self.game.playtime),
            font=(theme.FONT_FAMILY, 26, "bold"),
            text_color=theme.TEXT,
        )

        # position playtime beneath game description
        self.playtime_hours.grid(row=1, column=0, pady=(0, 5))

        # ___________________ STATISTICS: ACHIEVEMENT PROGRESS ______________

        # ACHIEVEMENT PROGRESS LABEL
        self.progress_label = ctk.CTkLabel(
            self.game_stats_frame,
            text="ACHIEVEMENT PROGRESS",
            font=(theme.FONT_FAMILY, 16, "bold"),
            text_color=theme.TEXT_DIM,
        )
        self.progress_label.grid(
            row=0, column=1, sticky="w", padx=20, pady=(0, 5)
        )

        # show the achievement completion percentage, or N/A if the game
        # has no achievements. It is rounded down so that 100% is only
        # shown for a game that is really complete
        if result["total_achievements"] > 0:
            percent = int(result["achievement_percentage"])
            progress_text = f"{percent}%"
        else:
            progress_text = "N/A"

        self.progress_percent = ctk.CTkLabel(
            self.game_stats_frame,
            text=progress_text,
            font=(theme.FONT_FAMILY, 26, "bold"),
            text_color=theme.TEXT,
        )
        self.progress_percent.grid(row=1, column=1, padx=20)

        # ___________________ STATISTICS: LAST PLAYED _______________________

        # LAST PLAYED LABEL
        self.last_played_label = ctk.CTkLabel(
            self.game_stats_frame,
            text="LAST PLAYED",
            font=(theme.FONT_FAMILY, 16, "bold"),
            text_color=theme.TEXT_DIM,
        )
        self.last_played_label.grid(
            row=0, column=2, sticky="w", padx=20, pady=(0, 5)
        )

        # LAST PLAYED DATE
        self.last_played_value = ctk.CTkLabel(
            self.game_stats_frame,
            text=format_date(self.game.last_played),
            font=(theme.FONT_FAMILY, 26, "bold"),
            text_color=theme.TEXT,
        )
        self.last_played_value.grid(row=1, column=2)

        # horizontal line
        self.stats_bottom_line = ctk.CTkFrame(
            self.game_details_frame,
            height=2,
            fg_color=theme.CARD_BORDER,
            corner_radius=0,
        )
        self.stats_bottom_line.pack(fill="x", pady=(15, 10))

        # ___________________ STATISTICS: COMPLETION STATUS _________________

        status_styles = {
            "Complete": (theme.BLUE, theme.TEXT),
            "Likely Complete": (theme.BLUE, theme.TEXT),
            "Incomplete": (theme.CARD_BORDER, theme.TEXT_DIM),
            "Manual Review": (theme.ORANGE, theme.TEXT),
        }
        border_color, text_color = status_styles.get(
            completion_status,
            (theme.CARD_BORDER, theme.TEXT_DIM),
        )

        # completion status label
        self.completion_heading = ctk.CTkLabel(
            self.game_details_frame,
            text="COMPLETION STATUS",
            font=(theme.FONT_FAMILY, 16, "bold"),
            text_color=theme.TEXT_DIM,
        )
        self.completion_heading.pack(anchor="w", pady=(25, 8))

        # status container
        self.completion_badge = ctk.CTkFrame(
            self.game_details_frame,
            fg_color=theme.CARD,
            border_width=1,
            border_color=border_color,
            corner_radius=10,
        )
        self.completion_badge.pack(anchor="w")

        # status text inside badge
        self.completion_badge_label = ctk.CTkLabel(
            self.completion_badge,
            text=completion_status or "Manual Review",
            font=(theme.FONT_FAMILY, 14, "bold"),
            text_color=text_color,
        )
        self.completion_badge_label.pack(padx=15, pady=6)

        self.manual_status_menu = ctk.CTkOptionMenu(
            self.game_details_frame,
            values=list(COMPLETION_STATUS_OPTIONS),
            command=self.change_manual_status,
        )
        self.manual_status_menu.set(completion_status or "Manual Review")
        self.manual_status_menu.pack(anchor="w", pady=(10, 0))

        if is_manual:
            self.clear_manual_button = ctk.CTkButton(
                self.game_details_frame,
                text="Clear manual status",
                font=(theme.FONT_FAMILY, 13),
                fg_color=theme.BUTTON_GRAY,
                hover_color=theme.BUTTON_GRAY_HOVER,
                command=self.clear_manual_status,
            )
            self.clear_manual_button.pack(anchor="w", pady=(8, 0))

    def change_manual_status(self, status):
        completion_classifier.set_manual_status(
            self.game.app_id,
            status,
        )
        self.create_details()

    def clear_manual_status(self):
        completion_classifier.clear_manual_status(self.game.app_id)
        self.create_details()

    # ______________________________ ACHIEVEMENTS ___________________________

    def show_achievements(self):

        # no cards have been added yet and there is no "show more" button
        self.cards_shown = 0
        self.more_button = None

        if self.achievements:
            self.show_more()

        else:
            # display a message when no achievement data is available
            self.empty_label = ctk.CTkLabel(
                self.achievements_list,
                text="No achievements available.",
                font=(theme.FONT_FAMILY, 20),
                text_color=theme.TEXT_DIM,
            )
            self.empty_label.pack(pady=20)

    def show_more(self):

        # hide the button while the cards are added, it is shown again
        # below if it is still needed
        if self.more_button is not None:
            self.more_button.pack_forget()

        # add the next group of achievement cards
        end = min(self.cards_shown + CARDS_PER_PAGE, len(self.achievements))

        for achievement in self.achievements[self.cards_shown : end]:
            self.add_card(achievement)

        self.cards_shown = end

        # if some achievements are still hidden, add a button to show them
        left = len(self.achievements) - self.cards_shown

        if left > 0:
            if self.more_button is None:
                self.more_button = ctk.CTkButton(
                    self.achievements_list,
                    font=(theme.FONT_FAMILY, 14),
                    fg_color=theme.BUTTON_BLUE,
                    hover_color=theme.BUTTON_BLUE_HOVER,
                    command=self.show_more,
                )

            self.more_button.configure(text=f"Show more ({left} left)")
            self.more_button.pack(pady=10)

    def add_card(self, achievement):

        # check whether the achievement has been unlocked
        unlocked = achievement.achieved == 1

        # convert codes like &quot; into normal text
        name = unescape(achievement.name or achievement.api_name)
        description = unescape(achievement.description or "")

        # choose an icon based on achievement status
        status_icon = "✪" if unlocked else "✩"

        # create the achievement card
        card = ctk.CTkFrame(
            self.achievements_list,
            fg_color="#0f1524" if unlocked else "#070a11",
            border_width=1,
            border_color=theme.CARD_BORDER if unlocked else theme.BACKGROUND,
            corner_radius=8,
        )
        card.pack(fill="x", pady=5)

        # create a container for the achievement information
        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True, padx=15, pady=12)

        # display the achievement name
        name_label = ctk.CTkLabel(
            info,
            text=name,
            font=(theme.FONT_FAMILY, 18, "bold"),
            text_color=theme.TEXT_DIM if unlocked else theme.TEXT_FADED,
            anchor="w",
        )
        name_label.pack(fill="x")

        # display the achievement description
        description_label = ctk.CTkLabel(
            info,
            text=description or "No description available.",
            font=(theme.FONT_FAMILY, 14),
            text_color=theme.TEXT_FADED,
            anchor="w",
            wraplength=450,
            justify="left",
        )
        description_label.pack(fill="x", pady=(4, 0))

        # display whether the achievement is unlocked
        status_label = ctk.CTkLabel(
            card,
            text=status_icon,
            font=(theme.FONT_FAMILY, 26),
            text_color=theme.TEXT_DIM if unlocked else theme.TEXT_FADED,
            width=50,
            anchor="center",
        )
        status_label.pack(side="right", padx=15)


# width of the cover image in pixels
COVER_WIDTH = 600

# long titles and descriptions wrap onto a new line at this width
TEXT_WIDTH = 500

# how many achievement cards are added at a time
CARDS_PER_PAGE = 50

# covers that were already downloaded, so each one is only fetched once
covers = {}

COMPLETION_STATUS_OPTIONS = (
    "Complete",
    "Likely Complete",
    "Incomplete",
    "Manual Review",
)


def short_name(name, limit=22):
    # shorten long game names so they fit in the sidebar
    if len(name) <= limit:
        return name
    return name[: limit - 1] + "…"


def format_hours(minutes):
    # convert playtime from minutes to hours, for example "5.7 h"
    return f"{minutes / 60:.1f} h"


def format_date(timestamp):
    # convert a unix timestamp to a date, or N/A if there is no timestamp
    if not timestamp:
        return "N/A"
    return datetime.fromtimestamp(timestamp).strftime("%b %d, %Y")


def get_cover(game, width=COVER_WIDTH):
    # return the game's cover as an image, or None if it can't be loaded
    if not game.cover_url:
        return None

    # download the cover from the url the backend saved, unless it was
    # already downloaded
    if game.app_id not in covers:
        try:
            response = httpx.get(
                game.cover_url, timeout=5, follow_redirects=True
            )
            response.raise_for_status()
            image = Image.open(BytesIO(response.content)).convert("RGBA")
        except (httpx.HTTPError, OSError):
            image = None

        covers[game.app_id] = image

    # keep the same shape as the original image
    image = covers[game.app_id]
    if image is None:
        return None
    height = round(width * image.height / image.width)
    return ctk.CTkImage(image, size=(width, height))


# ___________________________ Standalone Test _______________________________

# Standalone test for GameDetails.
# Only runs when this module is executed directly, from the project folder:
#     python -m frontend.components.game_details
# Does not run when GameDetails is imported by the main application.

if __name__ == "__main__":
    # create the application window
    window = ctk.CTk()
    window.geometry("1300x800")
    window.title("GamerQ - Game Details Test")

    # open the first game in the saved library, if there is one
    games = load_library()
    first_game = games[0] if games else None

    # pass the game into the page, it loads its own achievements
    details_page = GameDetails(window, game=first_game)

    # make the page fill the application window
    details_page.pack(fill="both", expand=True)

    # start the application
    window.mainloop()
