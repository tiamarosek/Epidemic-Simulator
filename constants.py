import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # folder this file is in
import pygame as pg


pg.init()
pg.font.init()

WIDTH = 1200 #window width
HEIGHT = 700 #window height
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 200, 100)
LIGHT_BLUE = (127, 127, 255)
PURPLE =  (255, 0, 255)
BG = (190, 190, 190) #background colour
BLUE = (2,59,116)
RED = (255, 0, 0)
PANEL_COLOUR = (20, 95, 125)
TITLE_COLOUR = (0, 134, 179)
X_center = WIDTH//2
Y_center = HEIGHT//2
CENTER = [X_center, Y_center]
BUTTON_COLOUR = (170, 225, 245)
FONT_LARGE = pg.font.SysFont("arial", 40)
FONT_MEDIUM = pg.font.SysFont("arial", 28)
FONT_SMALL = pg.font.SysFont("arial", 22)
FONT_EXTRA_SMALL = pg.font.SysFont("arial", 15)
FONT_SIZE_LARGE =  700
FONT_SIZE_MEDIUM = 28
FONT_SIZE_SMALL = 22
STATS_FONT = pg.font.SysFont(None, 24)
#title co-ords
title_x =150
title_y =50
pause_play_button_img =  pg.image.load(os.path.join(BASE_DIR, "assets", "pauseplaybutton.png"))
tickbox_button_img = pg.image.load(os.path.join(BASE_DIR, "assets", "tickbutton.png"))
FRAMES_PER_DAY = 60
BASE_LOCKDOWN_COST = 50000
COST_PER_INFECTED = 500
explanation_text = (
    "This simulation models the spread of a virus in a \n population over time.\n"
    "Each agent represents an individual with \n specific characteristics\n"
    "such as susceptibility, immunity, and compliance \n with interventions.\n"
    "You can observe how different factors, \n such as infection rates,\n"
    "lockdowns, and vaccination strategies, influence \n the overall outcome\n"
    "of the outbreak.\n"
    "The simulation aims to provide insights into how  \n interventions\n"
    "impact virus transmission and population health."
)
instructions_text = (
    "Use the sliders and input fields to adjust \n parameters like infection rate,\n"
    "recovery time, and compliance levels.\n"
    "Click the 'Start Simulation' button to run the \n simulation and watch the\n"
    "agents interact in real time.\n"
    "Use the 'Pause' button to stop the simulation \n temporarily or the 'Reset'\n"
    "button to restart with new settings.\n"
    "Observe the graphs and summary statistics on \n the dashboard to track\n"
    "infections, recoveries, and deaths over time."
)