import customtkinter as ctk
from . import theme
from backend.game_data import Game, Achievement
from backend.completion_classifer import classify_game_completion

class GameDetails(ctk.CTkFrame):
    def __init__(self, parent, game=None, achievements=None):
       
        # initialize the frame with a specific background color and corner radius
        super().__init__(parent,
                         fg_color=theme.BACKGROUND,
                         corner_radius=10)
        
        # store the game and achievements data
        self.game = game

        # store the achievements data or initialize an empty list
        if achievements is not None:
            self.achievements = achievements
        else: 
            self.achievements = []

        # call function to create the widgets for displaying game details
        self.create_widgets()

    def create_widgets(self):

        # create sidebar
        self.sidebar_frame = ctk.CTkFrame(
            self,
            width=220,
            fg_color=theme.PANEL,
            corner_radius=0
        )
        self.sidebar_frame.pack(
            side="left",
            fill="y"
        )
        self.sidebar_frame.pack_propagate(False)

        # add label to the sidebar for the user's collection
        self.collection_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="YOUR COLLECTION",
            font=(theme.FONT_FAMILY, 20, "bold"),
            text_color=theme.TEXT
        )
        self.collection_label.pack(
            fill="x",
            padx=20,
            pady=(20, 10)
        )

        # container for games in the user's collection
        self.collection_list = ctk.CTkScrollableFrame(
            self.sidebar_frame,
            fg_color="transparent",
            scrollbar_button_color=theme.CARD_BORDER,
            scrollbar_button_hover_color=theme.BLUE
        )

        self.collection_list._scrollbar.configure(width=8)

        self.collection_list.pack(fill="both", expand=True, padx=10, pady=10)

        # store buttons so their colours can be updated
        self.game_buttons = {}

        # TEMPORARY GAMES FOR TESTING
        games = ["Portal 2", "Stardew Valley", "Hollow Knight"]

        for game_name in games:
            button = ctk.CTkButton(
                self.collection_list,
                text=game_name,
                font=(theme.FONT_FAMILY, 14),
                fg_color="transparent",
                hover_color=theme.CARD,
                text_color=theme.BLUE if self.game and game_name == self.game.name else theme.TEXT_DIM,
                anchor="w",
                command=lambda name=game_name: self.select_game(name)
            )
            button.pack(fill="x", pady=3)

            self.game_buttons[game_name] = button

        #_________________________________________________________ DETAILS CONTAINER ________________________________________________________________________________
        self.details_container = ctk.CTkFrame(self,
                                              fg_color="transparent",
                                              corner_radius=10)

        # position container on the page
        self.details_container.pack(fill="both",
                                    side="left",
                                    expand=True,
                                    padx=20,
                                    pady=20)

        #________________________________________________________ GAME INFO/COVER FRAME ____________________________________________________________________________
        self.game_info_frame = ctk.CTkFrame(self.details_container,
                                            fg_color="transparent",
                                            corner_radius=10)

        # put this container at the top of the details container so that achievements can be displayed below it
        self.game_info_frame.pack(fill="x", pady=(20, 20))

        #_________________________________________________________ GAME INFO: COVER FRAME __________________________________________________________________________
        self.game_cover_frame = ctk.CTkFrame(self.game_info_frame,
                                             width=330,
                                             height=500,
                                             fg_color=theme.PANEL,
                                             corner_radius=10)

        # put game cover in the first column of the game info frame
        self.game_cover_frame.grid(row=0,
                                   column=0,
                                   padx=(20, 20),
                                   pady=(20, 20))

        #_________________________________________________________ GAME INFO: DETAILS FRAME ________________________________________________________________________
        
        # create a frame for the game details
        self.game_details_frame = ctk.CTkFrame(self.game_info_frame, 
                                               fg_color="transparent",
                                               corner_radius=10)

        
        # put game details in the second column of the game info frame
        self.game_details_frame.grid(row=0,
                                     column=1,
                                     padx=(20, 20),
                                     pady=(20, 20))


        #_________________________________________________________ ACHIEVEMENTS FRAME ____________________________________________________________________________
        self.achievements_frame = ctk.CTkFrame(
            self.details_container,
            fg_color="#06080e",
            border_color=theme.PANEL_BORDER,
            border_width=1,
            corner_radius=10
        )

        # put achievements frame below the game info frame
        self.achievements_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 20)
        )

        # ACHIEVEMENTS LABEL
        self.achievements_label = ctk.CTkLabel(
            self.achievements_frame,
            text="Achievements",
            font=(theme.FONT_FAMILY, 20, "bold"),
            text_color=theme.TEXT_DIM
        )

        # put label at the top left of the achievements frame
        self.achievements_label.pack(
            anchor="w",
            padx=20,
            pady=15
        )

        # create a scrollable container for achievement cards
        self.achievements_list = ctk.CTkScrollableFrame(
        self.achievements_frame,
        fg_color="transparent",
        scrollbar_button_color=theme.CARD_BORDER,
        scrollbar_button_hover_color=theme.BLUE
        )

        self.achievements_list._scrollbar.configure(width=8)

        self.achievements_list.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        # display an achievement card for each achievement
        if self.achievements:
            for achievement in self.achievements:

                # check whether the achievement has been unlocked
                unlocked = achievement.achieved == 1

                # choose an icon based on achievement status
                status_icon = "✪" if unlocked else "✩"

                # create the achievement card
                card = ctk.CTkFrame(
                    self.achievements_list,
                    fg_color=theme.BACKGROUND if unlocked else "#070a11",
                    border_width=1,
                    border_color=theme.CARD_BORDER if unlocked else theme.BACKGROUND,
                    corner_radius=8
                )
                card.pack(fill="x", pady=5)

                # create a container for the achievement information
                info = ctk.CTkFrame(card, fg_color="transparent")
                info.pack(side="left", fill="both", expand=True, padx=15, pady=12)

                # display the achievement name
                name_label = ctk.CTkLabel(
                    info,
                    text=achievement.name or achievement.api_name,
                    font=(theme.FONT_FAMILY, 18, "bold"),
                    text_color=theme.TEXT_DIM if unlocked else theme.TEXT_FADED,
                    anchor="w"
                )
                name_label.pack(fill="x")

                # display the achievement description
                description_label = ctk.CTkLabel(
                    info,
                    text=achievement.description or "No description available.",
                    font=(theme.FONT_FAMILY, 14),
                    text_color=theme.TEXT_FADED,
                    anchor="w",
                    wraplength=450,
                    justify="left"
                )
                description_label.pack(fill="x", pady=(4, 0))

                # display whether the achievement is unlocked
                status_label = ctk.CTkLabel(
                    card,
                    text=status_icon,
                    font=(theme.FONT_FAMILY, 26),
                    text_color=theme.TEXT_DIM if unlocked else theme.TEXT_FADED,
                    width=50,
                    anchor="center"
                )
                status_label.pack(side="right", padx=15)
        else:
            # display a message when no achievement data is available
            empty_label = ctk.CTkLabel(
                self.achievements_list,
                text="No achievements available.",
                font=(theme.FONT_FAMILY, 20),
                text_color=theme.TEXT_DIM
            )
            empty_label.pack(pady=20)


        #________________________________________________________ Check if a game is provided ____________________________________________________________________________
        
        if self.game:

            # TITLE LABEL
            self.title_label = ctk.CTkLabel(
                self.game_details_frame,
                text=self.game.name,
                font=(theme.FONT_FAMILY,
                      50,
                      "bold"),
                text_color=theme.TEXT
            )
            self.title_label.pack(anchor="w", pady=(10, 5))

            # GAME DESCRIPTION
            self.description_label = ctk.CTkLabel(self.game_details_frame,
                                                  text="Placeholder text for game description.", # change this to self.game.description or whatever will hold the description
                                                  font=(theme.FONT_FAMILY, 16),
                                                  text_color=theme.TEXT_FADED
                                                  )
            self.description_label.pack(anchor="w", pady=(20, 20))

            #_____________________________________________________________GAME STATISTICS_______________________________________________________________________________________
            
            # horizontal line to separate game description from statistics
            self.stats_top_line = ctk.CTkFrame(
                self.game_details_frame,
                height=2,
                fg_color=theme.CARD_BORDER,
                corner_radius=0
            )
            self.stats_top_line.pack(fill="x", pady=(10, 15))
            
            self.game_stats_frame = ctk.CTkFrame(self.game_details_frame,
                                                 fg_color="transparent")

            # put statistics beneath description
            self.game_stats_frame.pack(fill="x", pady=0)

            #__________________________________________________________ GAME STATISTICS: PLAYTIME ______________________________________________________________________________

            # convert playtime to hours
            hours = self.game.playtime / 60

            # PLAYTIME LABEL
            self.playtime_label = ctk.CTkLabel(self.game_stats_frame,
                                               text="PLAYTIME",
                                               font=(theme.FONT_FAMILY, 16, "bold"),
                                               text_color=theme.TEXT_DIM)

            #position playtime label above the playtime hours
            self.playtime_label.grid(row=0, column=0, sticky="w", pady=(0, 5))

            # PLAYTIME HOURS
            self.playtime_hours = ctk.CTkLabel(self.game_stats_frame,
                                               text=f"{hours:.1f} h",
                                               font=(theme.FONT_FAMILY, 26, "bold"),
                                               text_color=theme.TEXT
                                               )

            # position playtime beneath game description
            self.playtime_hours.grid(row=1, column=0, pady=(0, 5))

            #_________________________________________________________ GAME STATISTICS: ACHIEVEMENT PROGRESS ___________________________________________________________________
            
            # ACHIEVEMENT PROGRESS LABEL
            self.progress_label = ctk.CTkLabel(
                self.game_stats_frame,
                text="ACHIEVEMENT PROGRESS",
                font=(theme.FONT_FAMILY, 16, "bold"),
                text_color=theme.TEXT_DIM
            )
            self.progress_label.grid(row=0, column=1, sticky="w", padx=40, pady=(0, 5))

            # calculate achievement completion percentage
            if self.achievements:
                unlocked = sum(a.achieved for a in self.achievements)
                progress = (unlocked / len(self.achievements)) * 100
                progress_text = f"{progress:.0f}%"
            else:
                progress_text = "N/A"

            self.progress_percent = ctk.CTkLabel(
                self.game_stats_frame,
                text=progress_text,
                font=(theme.FONT_FAMILY, 26, "bold"),
                text_color=theme.TEXT
            )
            self.progress_percent.grid(row=1, column=1, padx=30)

            # horizontal line
            self.stats_bottom_line = ctk.CTkFrame(
                self.game_details_frame,
                height=2,
                fg_color=theme.CARD_BORDER,
                corner_radius=0
            )
            self.stats_bottom_line.pack(fill="x", pady=(15, 10))

            #__________________________________________________________ GAME STATISTICS: COMPLETION STATUS _______________________________________________________________________

            earned = sum(a.achieved == 1 for a in self.achievements)
            total = len(self.achievements)

            completion_status = classify_game_completion(earned, total)

            # completion status label
            self.completion_heading = ctk.CTkLabel(
                self.game_details_frame,
                text="COMPLETION STATUS",
                font=(theme.FONT_FAMILY, 16, "bold"),
                text_color=theme.TEXT_DIM
            )
            self.completion_heading.pack(anchor="w", pady=(25, 8))

            # status container
            self.completion_badge = ctk.CTkFrame(
                self.game_details_frame,
                fg_color=theme.CARD,
                border_width=1,
                border_color=theme.CARD_BORDER,
                corner_radius=10
            )
            self.completion_badge.pack(anchor="w")

            # status text inside badge
            self.completion_badge_label = ctk.CTkLabel(
                self.completion_badge,
                text=completion_status.value,
                font=(theme.FONT_FAMILY, 14, "bold"),
                text_color=theme.TEXT_DIM
            )
            self.completion_badge_label.pack(padx=15, pady=6)
            #__________________________________________________________ GAME STATISTICS: LAST PLAYED _______________________________________________________________________
            
            # IMPLEMENT IF BACKEND CAN RETRIEVE THIS DATA
            
            #self.last_played_label = ctk.CTkLabel(
            #    self.game_stats_frame,
            #    text="LAST PLAYED",
            #    font=(theme.FONT_FAMILY, 16, "bold"),
            #    text_color=theme.TEXT_DIM
            #)
            #self.last_played_label.grid(row=0, column=2, sticky="w", padx=40, pady=(0, 5))

            #self.last_played_value = ctk.CTkLabel(
            #    self.game_stats_frame,
            #    text="N/A",
            #    font=(theme.FONT_FAMILY, 26, "bold"),
            #    text_color=theme.TEXT
            #)
            #self.last_played_value.grid(row=1, column=2)


        # if no game is provided, display a message indicating that no game is selected
        else:
            self.title_label = ctk.CTkLabel(
                                            self.details_container,
                                            text="No game selected",
                                            font=(theme.FONT_FAMILY, 26, "bold"),
                                            text_color=theme.TEXT
            )
            self.title_label.pack(anchor="w", pady=(10, 5))

    def select_game(self, game_name):

        # update the selected game's colour in the sidebar
        for name, button in self.game_buttons.items():
            button.configure(
                text_color=theme.BLUE if name == game_name else theme.TEXT_DIM
            )

#__________________________________________________________ Standalone Test _______________________________________________________________________________________

# Standalone test for GameDetails.
# Only runs when this module is executed directly.
# Does not run when GameDetails is imported by the main application.

if __name__ == "__main__":

    # create the application window
    window = ctk.CTk()
    window.geometry("1000x700")
    window.title("GamerQ - Game Details Test")
    
    # create a sample game to test the game details page
    test_game = Game(
        app_id=620,
        name="Portal 2",
        platform="Steam",
        playtime=240,
        icon_url=None
    )

    # create sample achievements to test the achievement cards
    test_achievements = [
        Achievement(
            api_name="ACH_TEST_1",
            achieved=1,
            unlock_time=1720000000,
            name="Wake Up Call",
            description="Complete the first challenge."
        ),
        Achievement(
            api_name="ACH_TEST_2",
            achieved=0,
            unlock_time=0,
            name="Into the Unknown",
            description="Discover a hidden area."
        ),
        Achievement(
            api_name="ACH_TEST_3",
            achieved=0,
            unlock_time=0,
            name="Master Explorer",
            description="Complete every challenge."
        )
    ]

    # pass the sample game and achievements into the page
    details_page = GameDetails(
        window,
        game=test_game,
        achievements=test_achievements
    )

    # make the page fill the application window
    details_page.pack(fill="both", expand=True)

    # start the application
    window.mainloop()
