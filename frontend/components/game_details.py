import customtkinter as ctk
from . import theme
from backend.game_data import Game, Achievement

class GameDetails(ctk.CTkFrame):
    def __init__(self, parent, game=None, achievements=None):
       
        # initialize the frame with a specific background color and corner radius
        super().__init__(parent,
                         fg_color=theme.SURFACE,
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

        #_________________________________________________________ DETAILS CONTAINER ________________________________________________________________________________
        self.details_container = ctk.CTkFrame(self,
                                              fg_color=theme.SURFACE,
                                              corner_radius=10)

        # position container on the page
        self.details_container.pack(fill="both",
                                    expand=True,
                                    padx=20,
                                    pady=20)

        #________________________________________________________ GAME INFO/COVER FRAME ____________________________________________________________________________
        self.game_info_frame = ctk.CTkFrame(self.details_container,
                                            fg_color=theme.SURFACE,
                                            corner_radius=10)

        # put this container at the top of the details container so that achievements can be displayed below it
        self.game_info_frame.pack(fill="x", pady=(20, 20))

        #_________________________________________________________ GAME INFO: COVER FRAME __________________________________________________________________________
        self.game_cover_frame = ctk.CTkFrame(self.game_info_frame,
                                             width=250,
                                             height=350,
                                             fg_color=theme.SIDEBAR,
                                             corner_radius=10)

        # put game cover in the first column of the game info frame
        self.game_cover_frame.grid(row=0,
                                   column=0,
                                   padx=(20, 20),
                                   pady=(20, 20))

        #_________________________________________________________ GAME INFO: DETAILS FRAME ________________________________________________________________________
        
        # create a frame for the game details
        self.game_details_frame = ctk.CTkFrame(self.game_info_frame, 
                                               fg_color=theme.SURFACE,
                                               corner_radius=10)

        
        # put game details in the second column of the game info frame
        self.game_details_frame.grid(row=0,
                                     column=1,
                                     padx=(20, 20),
                                     pady=(20, 20))

        #________________________________________________________ Check if a game is provided ____________________________________________________________________________
        
        if self.game:

            # TITLE LABEL
            self.title_label = ctk.CTkLabel(
                self.game_details_frame,
                text=self.game.name,
                font=(theme.FONT_FAMILY,
                      32,
                      "bold"),
                text_color=theme.TEXT
            )
            self.title_label.pack(anchor="w", pady=(10, 5))

            # GAME DESCRIPTION
            self.description_label = ctk.CTkLabel(self.game_details_frame,
                                                  text="Placeholder text for game description.", # change this to self.game.description or whatever will hold the description
                                                  font=(theme.FONT_FAMILY, 14),
                                                  text_color=theme.MUTED
                                                  )
            self.description_label.pack(anchor="w", pady=(20, 20))

            #_____________________________________________________________GAME STATISTICS_______________________________________________________________________________________
            self.game_stats_frame = ctk.CTkFrame(self.game_details_frame,
                                                 fg_color=theme.SURFACE)

            # put statistics beneath description
            self.game_stats_frame.pack(fill="x", pady=(20, 0))

            #__________________________________________________________ GAME STATISTICS: PLAYTIME ______________________________________________________________________________

            # convert playtime to hours
            hours = self.game.playtime / 60

            # PLAYTIME LABEL
            self.playtime_label = ctk.CTkLabel(self.game_stats_frame,
                                               text="PLAYTIME",
                                               font=(theme.FONT_FAMILY, 14, "bold"),
                                               text_color=theme.MUTED)

            #position playtime label above the playtime hours
            self.playtime_label.grid(row=0, column=0, sticky="w", pady=(0, 5))

            # PLAYTIME HOURS
            self.playtime_hours = ctk.CTkLabel(self.game_stats_frame,
                                               text=f"{hours:.1f}",
                                               font=(theme.FONT_FAMILY, 20, "bold"),
                                               text_color=theme.TEXT
                                               )

            # position playtime beneath game description
            self.playtime_hours.grid(row=1, column=0, pady=(0, 5))

            #_________________________________________________________ GAME STATISTICS: ACHIEVEMENT PROGRESS ___________________________________________________________________
            
            # ACHIEVEMENT PROGRESS LABEL
            self.progress_label = ctk.CTkLabel(
                self.game_stats_frame,
                text="ACHIEVEMENT PROGRESS",
                font=(theme.FONT_FAMILY, 14, "bold"),
                text_color=theme.MUTED
            )
            self.progress_label.grid(row=0, column=1, padx=30, sticky="w")

            # Calculate achievement completion percentage
            if self.achievements:
                unlocked = sum(a.achieved for a in self.achievements)
                progress = (unlocked / len(self.achievements)) * 100
                progress_text = f"{progress:.0f}%"
            else:
                progress_text = "N/A"

            self.progress_percent = ctk.CTkLabel(
                self.game_stats_frame,
                text=progress_text,
                font=(theme.FONT_FAMILY, 18, "bold"),
                text_color=theme.TEXT
            )
            self.progress_percent.grid(row=1, column=1, padx=30)

            #__________________________________________________________ GAME STATISTICS: LAST PLAYED _______________________________________________________________________
            self.last_played_label = ctk.CTkLabel(
                self.game_stats_frame,
                text="LAST PLAYED",
                font=(theme.FONT_FAMILY, 14, "bold"),
                text_color=theme.MUTED
            )
            self.last_played_label.grid(row=0, column=2, sticky="w")

            self.last_played_value = ctk.CTkLabel(
                self.game_stats_frame,
                text="N/A",
                font=(theme.FONT_FAMILY, 18, "bold"),
                text_color=theme.TEXT
            )
            self.last_played_value.grid(row=1, column=2)


        # if no game is provided, display a message indicating that no game is selected
        else:
            self.title_label = ctk.CTkLabel(
                                            self.details_container,
                                            text="No game selected",
                                            font=(theme.FONT_FAMILY, 20, "bold"),
                                            text_color=theme.TEXT
            )
            self.title_label.pack(anchor="w", pady=(10, 5))



# code to test this file directly, without running the entire application
if __name__ == "__main__":

    # Create the application window.
    window = ctk.CTk()
    window.geometry("1000x700")
    window.title("GamerQ - Game Details Test")
    
    # Create a sample game to test the game details page.
    test_game = Game(
        app_id=620,
        name="Portal 2",
        platform="Steam",
        playtime=240,
        icon_url=None
    )

    # Create the game details page using the sample game.
    details_page = GameDetails(window, game=test_game)


    # Make the page fill the application window.
    details_page.pack(fill="both", expand=True)

    # Start the application.
    window.mainloop()
