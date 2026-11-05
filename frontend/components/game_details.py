import customtkinter as ctk
from . import theme

class GameDetails(ctk.CTkFrame):
    def __init__(self, parent, game=None, achievements=None):
       
        # initialize the frame with a specific background color and corner radius
        super().__init__(parent,
                         fg_color=theme.SURFACE,
                         corner_radius=10
                         )
        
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

        # create container for game details
        self.details_container = ctk.CTkFrame(self, fg_color=theme.SURFACE,
                                              corner_radius=10)

        # position contianer on the page
        self.details_container.pack(fill="both",
                                    expand=True,
                                    padx=20,
                                    pady=20)

        # check if a game is provided
        if self.game:

            # create labels for the game title and deescription
            self.title_label = ctk.CTkLabel(
                self,
                text=self.game.name,
                font=(theme.FONT_FAMILY,
                      20,
                      "bold"),
                text_color=theme.TEXT
            )
            self.title_label.pack(pady=(10, 5))

            self.description_label = ctk.CTkLabel(self,
                                                  text="Placeholder text for game description.", # change this to self.game.description or whatever will hold the description
                                                  font=(theme.FONT_FAMILY, 14),
                                                  text_color=theme.MUTED
                                                  )
            self.description_label.pack(pady=(0, 10))

        # if no game is provided, display a message indicating that no game is selected
        else:
            self.title_label = ctk.CTkLabel(
                self, text="No game selected", font=(theme.FONT_FAMILY, 20, "bold"), text_color=theme.TEXT
            )
            self.title_label.pack(pady=(10, 5))