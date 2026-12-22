import random

import pygame as pg
import agents
#from pygame.draw_py import draw_line
import textbox
#import sys
import constants as con
#import sqlite3
from database import load_viruses, save_intervention, get_lockdown_actions, save_policy, get_policy
from database import insert_test_input, save_historic_simulation
from database import save_simulation, load_simulation_params, get_simulation_id_by_name, save_timestep_data, get_simulation_results, clear_simulation_results
from summary_stats import display_stats
from zones import draw_zones,initialise_zones
from graphs import create_graph_surface, save_simulation_graph_pdf, save_graph_pdf
from forecast import ar1_prediction
import reinforcement_learning as rl
#----------initialise---------
pg.init()
pg.font.init()
#------------------screen---------------------
screen = pg.display.set_mode((con.WIDTH, con.HEIGHT))
pg.display.set_caption("Virus Simulator")
clock = pg.time.Clock()

#---------------------------global variables-------------
running = True
current_day = 0
day_timer = 0
current_page = 'launch_page'
previous_page = 'launch_page'
simulation_running = False
agentArr = []
current_speed_mult = 1
historic_virus = 0
population_size = 0
initial_infected = 0
sim_name = None
sim_duration = 0
current_simulation_name = None
current_simulation_id= None #stores id of current simulation
results = [ ]
compliance_rate = 0.0
#hospital_capacity =0
#FRAMES_PER_DAY = 60  # Base frames for one day at normal speed
# Load all virus data from database once
virus_dict = load_viruses()
#mask_mandate_active = False
mask_mandate_active = False #bool is it active
mask_mandate_start_day = -20 #when mandate first started
last_mask_day = -20  # so the first mandate can start immediately
MASK_DURATION = 14 #how long mandate lasts for
MASK_COOLDOWN = 20 #delay before imposing another mandate
MASK_EFFECTIVENESS = 0.5  # reduces infection probability by 50% for compliant agents
#MASK_COOLDOWN = 11  # delay before mask mandate takes effect
# On-screen message system
onscreen_message = ""
message_timer = 0 #how long message has been showing for
MESSAGE_DURATION = 180  # Frames to show message (3 seconds at 60fps)
#current_hospitalised = 0

# Budget system
initial_budget = 150000000  # Default from slider
current_budget = initial_budget
MASK_MANDATE_COST = 100000  # 100k per mandate

# Vaccine constants
VACCINE_TYPE1_NAME = "Quick Vaccine" #name of vaccine
VACCINE_TYPE1_DESC = "Fast to produce, cheap, less effective" #description
VACCINE_TYPE1_COST = 50000  # Cheaper
VACCINE_TYPE1_PRODUCTION_TIME = 7  # Days to produce
VACCINE_TYPE1_EFFECTIVENESS = 0.4  # 40% effective

VACCINE_TYPE2_NAME = "Advanced Vaccine" #name of vaccine
VACCINE_TYPE2_DESC = "Slow to produce, expensive, highly effective" #desctiption
VACCINE_TYPE2_COST = 200000  # More expensive
VACCINE_TYPE2_PRODUCTION_TIME = 21  # Days to produce
VACCINE_TYPE2_EFFECTIVENESS = 0.65  # 65% effective

# Vaccine state tracking
VACCINE_INACTIVE = 0
VACCINE_PRODUCING = 1
VACCINE_ACTIVE = 2
vaccine_state = VACCINE_INACTIVE  # 0=inactive, 1=producing, 2=active
vaccine_type_selected = 0  # 1 or 2
#time lags
vaccine_production_start_day = 0 #start of making
vaccine_production_end_day = 0 #end of making
vaccine_effectiveness = 0 #default effectiveness
vaccine_cost = 0 #default cost
#db storage
vaccine_start_day = 0
vaccine_end_day = 0

#lockdown
lockdown_active = False
lockdown_start_day = None
lockdown_end_day = None
#dashboard
current_graph = 'infected'
Q = rl.init_q_table()
draw_policy = False
#---------------------------------------------------------------------------------------------------------
virus_name_box = textbox.TextBox(x=con.WIDTH // 2 - 200, y=con.HEIGHT - 60, width=400, height=50)

load_virus_box = textbox.TextBox(x=con.WIDTH // 2 - 200, y=con.HEIGHT - 60, width=250, height=50)


launch_button_size = 200
launch_button_rect = pg.Rect(
    (con.WIDTH - launch_button_size) // 2,
    (con.HEIGHT - launch_button_size) // 2,
    launch_button_size,
    launch_button_size
)


#----button class------------
class Button:
    def __init__(self, txt: str, x_pos: int, y_pos: int, pWidth: int, pHeight: int, screen, colour, image = None, enabled=True, no_hover=False,
                 font_size=con.FONT_SMALL,use_image = False):
        self.text = txt #text in button
        self.x_pos = x_pos # x co-ord of button
        self.y_pos = y_pos # y co-ord of button
        self.width = pWidth # width of button
        self.height = pHeight # height of button
        self.screen = screen # which surface to render the button on
        self.base_colour = colour  # Store original color
        self.current_colour = colour  # Current display color
        self.enabled = enabled #New parameter to disable buttons
        self.no_hover = no_hover  # New parameter to disable hover effects
        self.button = pg.Rect(x_pos, y_pos, pWidth, pHeight) # create a rectangular button
        self.is_hovered = False # boolean flag to see if the button is being hovered over
        self.is_clicked = False # boolean flag to see if the button is being clicked
        self.click_timer = 0 # click delays
        #self.font = con.FONT_SMALL
        self.font = font_size
        self.image = image #insert image
        self.use_image = use_image #boolean flag to see if img is needed


    def update(self):
        mouse_pos = pg.mouse.get_pos()

        # Check if mouse is hovering over button
        self.is_hovered = self.button.collidepoint(mouse_pos) and not self.no_hover

        # Update click timer
        if self.is_clicked:
            self.click_timer -= 1
            if self.click_timer <= 0:
                self.is_clicked = False

        # Determine current color based on state
        if self.is_clicked and not self.no_hover:
            # Clicked state - darker color (only if hover is enabled)
            self.current_colour = self.darken_color(self.base_colour, 0.3)
        elif self.is_hovered and not self.no_hover:
            # Hovered state - lighter color (only if hover is enabled)
            self.current_colour = self.lighten_color(self.base_colour, 0.2)
        else:
            # Normal state
            self.current_colour = self.base_colour

    def lighten_color(self, color, factor=0.2):
        """Make a color lighter"""
        r, g, b = color #defines colour parameters
        return (
            min(255, int(r + (255 - r) * factor)),#red
            min(255, int(g + (255 - g) * factor)),#blue
            min(255, int(b + (255 - b) * factor))#green
        )

    def darken_color(self, color, factor=0.3):
        """Make a color darker"""
        r, g, b = color #defines colour parameters
        return (
            max(0, int(r * (1 - factor))),#red
            max(0, int(g * (1 - factor))),#blue
            max(0, int(b * (1 - factor)))#green
        )

    def draw(self):
        # Update button state
        self.update()

        # Draw button background with current color
        pg.draw.rect(self.screen, self.current_colour, self.button)

        # Draw button border - thicker when hovered (if hover is enabled)
        if self.no_hover:
            border_width = 2
            border_color = con.BLACK
        else:
            border_width = 3 if self.is_hovered else 2
            border_color = con.BLUE if self.is_hovered else con.BLACK
        pg.draw.rect(self.screen, border_color, self.button, border_width)

        # Render text - white when clicked for better contrast (only if hover is enabled)
        if self.is_clicked and not self.no_hover:
            text_color = con.WHITE
        else:
            text_color = con.BLACK
        text_surface = self.font.render(self.text, True, text_color)

        # Center text in button
        text_x = self.x_pos + (self.width // 2) - (text_surface.get_width() // 2)
        text_y = self.y_pos + (self.height // 2) - (text_surface.get_height() // 2)

        self.screen.blit(text_surface, (text_x, text_y))

        #add an image to a button:
        if self.use_image:
            #resize image to match button size
            self.image =pg.transform.scale(self.image,(self.width, self.height))
            #create rectangle for img, use top left corner
            image_rect = self.image.get_rect(topleft=(self.x_pos, self.y_pos))
            #draw the img on the screen
            screen.blit(self.image, image_rect)

    def check_click(self, event):
        #disabled buttons do not respond to clicks
        if not self.enabled:
            return False
        #check for button press (specifically left button)
        #ensures click is only processed once per press
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            #check whether click is within button space
            if self.button.collidepoint(event.pos):
                #apply hover effect if enabled
                if not self.no_hover:
                    self.is_clicked = True #button marked as clicked
                    self.click_timer = 10 #click shows visible for 10 secs
                return True#tells program button has been clicked

        return False#if any of the conditions fail, button not marked as clicked
#------------slider class---------
class Slider:
    def __init__(
        self, pos: tuple, size: tuple, init_val: float, min_val:int, max_val: int, label: str, is_int: bool = False,
        label_on_top: bool = False, default_knob_pos: bool = False ):
        self.pos = pos#position of slider
        self.size = size#size of slider
        self.slider_left = (pos[0] - size[0]) // 2 #left of slider bar
        self.slider_right = (pos[0] + size[0]) // 2 #right of slider bar
        self.slider_top = (pos[1] - size[1]) // 2#middle of slider bar
        self.init_val = init_val
        self.min_val = min_val#minimum value of slider
        self.max_val = max_val#maximum value of slider
        self.slider_bar = pg.Rect(self.slider_left, self.slider_top, self.size[0], self.size[1]) #create slider bar w/ rectangle
        self.knob_y = self.slider_top + size[1] // 2 #y co-ord of knob centre
        self.knob_radius = size[1] // 2 + 4 #knob radius
        self.is_int = is_int #is associated parameter an integer?
        self.label = label #name of parameter to be set
        self.font = pg.font.SysFont(None, 24) #font for label

        self.label_on_top = label_on_top #bool about where to label the slider
        self.default_knob_pos = default_knob_pos#bool about setting the knob in a default position
        self.ratio = (self.init_val-self.min_val) / (self.max_val - self.min_val)
        self.knob_x = self.slider_left + self.ratio * (self.slider_right-self.slider_left) # x co-ord of knob centre
        self.knob_x = max(self.slider_left, min(self.slider_right, self.knob_x))

        self.clamped_init_val = max(self.min_val, min(self.max_val, self.init_val))
        self.normalised_pos = (self.knob_x - self.slider_left) / (self.slider_right - self.slider_left)
        self.current_val = self.get_value()  # current val of slider

        # #condition to determine x position of knob
        # if self.default_knob_pos == True:
        #     #work out how far the knob is along the slider (val from 0 to 1):
        #     ratio = (self.default_knob_pos) / (self.max_val - self.min_val)
        #     #calc how for along the knob should be in relation to left pos of slider
        #     self.knob_x = self.slider_left + ratio * (self.slider_right - self.slider_left)



    def render(self,screen):
        """method to render the slider on screen"""
        pg.draw.rect(screen, con.LIGHT_BLUE, self.slider_bar)
        pg.draw.circle(screen, con.BLACK, (self.knob_x, self.knob_y), self.knob_radius)

    def move_slider(self, mouse_pos):
        """method to move the slider on screen"""
        self.min_x = self.slider_left + self.knob_radius #minimum value of slider
        self.max_x = self.slider_right - self.knob_radius #maximum value of slider
        # Clamp knob centre so the full knob stays inside the slider bar
        self.knob_x = max(self.min_x, min(self.max_x, mouse_pos[0]))
        #re calculate normalised position (0 to 1)
        self.normalised_pos = (self.knob_x - self.min_x) / (self.max_x - self.min_x)
       #update current value
        self.current_val = self.get_value()


    def get_value(self):
        """method to get the current value"""
        slider_width = self.slider_right - self.slider_left -1 #calc range of values
        knob_val = self.knob_x - self.slider_left #calc current knob position relative to slider
        return_val = self.normalised_pos*(self.max_val - self.min_val) + self.min_val# calc knob value on slider
        if not self.is_int:
            return round(return_val, 2)#round to 2dp
        else:
            return int(return_val) #if value is an integer


    def display_value(self,screen):
        """method to display the current value"""
        text = f"{self.label}: {self.get_value()}" #how parameters will be labelled
        text_surface = self.font.render(text, True, con.WHITE)#turn text into image
        if not self.label_on_top:
            screen.blit(text_surface, (self.slider_right + 15, self.slider_top - 4)) #display text to the right
        else:
            screen.blit(text_surface, (self.slider_left, self.slider_top - self.size[1]-8))  # display text on top

# Create buttons list with different colors
start_y = 180
menuButtonsArr = [
    Button(' ', con.WIDTH // 2 - 570, start_y,
           400, 500, screen = screen, colour= con.WHITE ,image = None, enabled=False, no_hover=True,use_image=False),
                                                #made change here, disabled button, disabled hover
    Button('HISTORIC VIRUS',
           con.WIDTH // 2 - 150, start_y + 80,
           300, 60, screen, con.PANEL_COLOUR),

    Button('CUSTOM VIRUS',
           con.WIDTH // 2 - 150, start_y + 160,
           300, 60, screen, con.BLUE),
    Button('LOAD SIMULATION',
           con.WIDTH // 2 - 150, start_y + 220,
           300, 60, screen, con.BLUE),

    Button(' ',
           con.WIDTH // 2 + 170, start_y,
           400, 500, screen, con.DARK_GREEN, enabled=False, no_hover=True),
]                                                #made change here, disabled button, disabled hover
#nav buttons:
backButton = Button('BACK', 150,(con.HEIGHT-50),120,40,screen,con.GREEN,True)
nextButton = Button('NEXT', (con.WIDTH-150),(con.HEIGHT-50),120,40,screen,con.GREEN,True)
saveButton = Button('SAVE', (con.WIDTH-300),(con.HEIGHT-50),120,40,screen,con.GREEN,True)

sliders_x =con.X_center+650 #x co-ord of sliders to be place
sliders_y =con.Y_center #y co-ord of sliders to be placed
#array of sliders of custom page
customSlidersArr = [
            Slider((sliders_x, sliders_y+35), (500, 20), 50, 10, 200 ,'Population Size', True),
Slider((sliders_x, sliders_y+110), (500, 20), 3, 1, 170,'Initial Number of Infected Agents',True),
Slider((sliders_x, sliders_y+185), (500, 20), 0.05, 0, 1,'Infection Rate'),
Slider((sliders_x, sliders_y+260), (500, 20), 0.01, 0, 1,'Death Rate'),
Slider((sliders_x, sliders_y+335), (500, 20), 150000000, 0, 1000000000000,'Budget',True),
Slider((sliders_x, sliders_y+560), (500, 20), 10, 1, 100000,'Immunity Period (Days)',True),
Slider((sliders_x, sliders_y+635), (500, 20), 10, 3, 100000,'Infection Period (Days)',True),
Slider((sliders_x, sliders_y+410), (500, 20), 0.75, 0, 1,'Compliance Rate')
        ]
#array of sliders for historic page
historicSlidersArr = [Slider((sliders_x-650, sliders_y+30), (500, 20), 50, 0, 200 ,'Population Size', True),
Slider((sliders_x-650, sliders_y+105), (500, 20), 3, 1, 170,'Initial Number of Infected Agents',True),
Slider((sliders_x-650, sliders_y+330), (500, 20), 150000000, 0, 1000000000000,'Budget',True),
Slider((sliders_x-650, sliders_y+185), (500, 20), 0.75, 0, 1,'Compliance Rate')
]
#array of buttons for historic page
historicButtonsArr = [
Button('COVID-19',(3 * con.WIDTH) // 4,con.HEIGHT // 7 +100,150,100,screen,con.LIGHT_BLUE,font_size=con.FONT_LARGE,use_image =False),
Button('EBOLA',((3 * con.WIDTH) // 4),(con.HEIGHT // 7 +200),150,100, screen,con.LIGHT_BLUE,font_size=con.FONT_LARGE,use_image =False),
Button('HIV',((3 * con.WIDTH) // 4) , con.HEIGHT // 7 +300, 150,100,screen,  con.LIGHT_BLUE,font_size=con.FONT_LARGE,use_image =False)
]


#on simulation page
slider_width  = int(con.WIDTH * 0.14)
slider_height = int(con.HEIGHT * 0.02)
slider_gap    = int(con.HEIGHT * 0.2)
slider_cx = int(con.WIDTH * 0.11) #slider centre x co-ord
slider_start_cy = int(con.HEIGHT * 0.55) #slider centre y co-ord

#simulation space
sim_width  = int(con.WIDTH * 0.56)
sim_height = int(con.HEIGHT * 0.63)

simulation_area = pg.Rect(
    con.X_center - sim_width // 2,
    con.Y_center - sim_height // 2,
    sim_width,
    sim_height
)

day_banner = Button(
txt="DAY: 0",
    x_pos=con.X_center - int(con.WIDTH * 0.5) // 2,
    y_pos=int(con.HEIGHT * 0.03),
    pWidth=int(con.WIDTH * 0.5),
    pHeight=int(con.HEIGHT * 0.085),
    screen=screen,
    colour=con.PANEL_COLOUR,
    enabled=False,
    no_hover=True,
    font_size=con.FONT_LARGE
)

key_panel = Button(
txt=" ",
    x_pos=int(con.WIDTH * 0.02),
    y_pos=con.Y_center - int(con.HEIGHT * 0.43) // 2 - int(con.HEIGHT * 0.08),
    pWidth=int(con.WIDTH * 0.17),
    pHeight=int(con.HEIGHT * 0.43),
    screen=screen,
    colour=con.PANEL_COLOUR,
    enabled=False,
    no_hover=True
)

edit_params_panel = Button(
    txt="EDIT PARAMETERS",
    x_pos=key_panel.x_pos,
    y_pos=con.HEIGHT - int(con.HEIGHT * 0.27) - int(con.HEIGHT * 0.04),
    pWidth=int(con.WIDTH * 0.17),
    pHeight=int(con.HEIGHT * 0.27),
    screen=screen,
    colour=con.PANEL_COLOUR,
    enabled=False,
    no_hover=True
)

stats_panel = Button(
    txt="  ",
    x_pos=con.WIDTH - int(con.WIDTH * 0.18) - int(con.WIDTH * 0.02),
    y_pos=key_panel.y_pos,
    pWidth=int(con.WIDTH * 0.18),
    pHeight=int(con.HEIGHT * 0.23),
    screen=screen,
    colour=con.PANEL_COLOUR,
    enabled=False,
    no_hover=True,
    font_size=con.FONT_SMALL
)


run_simulation_button = Button(
    txt="  ",
    x_pos=256,
    y_pos=600,
    pWidth=int(102),
    pHeight=int(94),
    screen=screen,
    colour=con.DARK_GREEN,
    image= con.pause_play_button_img,
    use_image= True)

intervention_panel = Button(
    txt="  ",
    x_pos=stats_panel.x_pos,
    y_pos=stats_panel.y_pos + stats_panel.height+30,
    pWidth=stats_panel.width,
    pHeight=349,
    screen=screen,
    colour=con.PANEL_COLOUR,
    enabled=False,
    no_hover=True,)




SimulationPageSlidersArr = [Slider(pos=(con.X_center+ int(con.WIDTH*0.5) , con.HEIGHT + int(con.HEIGHT*0.93)),
    size=(slider_width, slider_height),
    init_val=1,
    min_val=0.5,
    max_val=2,
    label="Speed",
    is_int=False,
    label_on_top=True,
    default_knob_pos=True),
    Slider(pos=(int(con.WIDTH * 0.02) +220, 1100+slider_gap),
    size=(slider_width, slider_height),
    init_val=0.3,
    min_val=0,
    max_val=100,
    label="Label 1",
    label_on_top=True),
Slider(pos=(int(con.WIDTH * 0.02) +220,1100),
    size=(slider_width, slider_height),
    init_val=0.3,
    min_val=0,
    max_val=100,
    label="Label2",
    label_on_top=True)
]
lockdownButton = Button(" ", intervention_panel.x_pos+132,intervention_panel.y_pos+100,25,25,screen,con.BUTTON_COLOUR,con.tickbox_button_img, use_image=True)
maskButton = Button(" ", intervention_panel.x_pos+170,intervention_panel.y_pos+158,25,25,screen,con.BUTTON_COLOUR,con.tickbox_button_img, use_image=True)
vaccine1Button = Button(" ", intervention_panel.x_pos + 120, intervention_panel.y_pos + 208, 25, 25, screen, con.BUTTON_COLOUR, con.tickbox_button_img, use_image=True)
vaccine2Button = Button(" ", intervention_panel.x_pos + 120, intervention_panel.y_pos + 258, 25, 25, screen, con.BUTTON_COLOUR, con.tickbox_button_img, use_image=True)

# interventionButtonsArr = [Button(" ", intervention_panel.x_pos+132,intervention_panel.y_pos+100,25,25,screen,con.BUTTON_COLOUR,con.tickbox_button_img, use_image=True),
#  Button(" ", intervention_panel.x_pos+170,intervention_panel.y_pos+158,25,25,screen,con.BUTTON_COLOUR,con.tickbox_button_img, use_image=True),
# Button(" ", intervention_panel.x_pos+120,intervention_panel.y_pos+208,25,25,screen,con.BUTTON_COLOUR,con.tickbox_button_img, use_image=True)
# ]

sim_next= nextButton

horizon_slider = Slider(pos=(2100, 305),
                        size=(slider_width, slider_height),
                        init_val=5,
                        min_val=0,
                        max_val=100,
                        label="horizon",
                        label_on_top=True,
                        is_int=True)

def draw_message():
    """Draw simple message at top of screen"""
    if message_timer > 0:
        # Create font
        font = con.FONT_MEDIUM

        # Render text
        text_surface = font.render(message_text, True, message_color)

        # Position at top center
        text_x = con.WIDTH // 2 - text_surface.get_width() // 2
        text_y = 100

        bg_rect = pg.Rect(text_x - 10, text_y - 5,
                          text_surface.get_width() + 20,
                          text_surface.get_height() + 10)
        pg.draw.rect(screen, con.PANEL_COLOUR, bg_rect)
        pg.draw.rect(screen, con.WHITE, bg_rect, 2)  # Border

        # Draw text
        screen.blit(text_surface, (text_x, text_y))

def start_vaccine_production(vacc_type):
    """produce a vaccine"""
    global vaccine_state, vaccine_production_start_day, vaccine_production_end_day, vaccine_effectiveness, vaccine_cost
    global  current_budget, message_text, message_timer, message_color
    #ensure sufficient funds
    if vacc_type == 1:
        cost = VACCINE_TYPE1_COST
        if current_budget < cost:
            message_text = f"Insufficient budget for Quick Vaccine! Need £{cost - current_budget:,} more"
            message_timer = 120
            message_color = con.RED
            return False
    else:
        cost = VACCINE_TYPE2_COST
        if current_budget < cost:
            message_text = f"Insufficient budget for Quick Vaccine! Need £{cost - current_budget:,} more"
            message_timer = 120
            message_color = con.RED
            return False

    current_budget -= cost #deduct cost from budget

    # Set vaccine parameters based on type
    if vacc_type == 1:
        vaccine_type_selected = 1
        vaccine_effectiveness = VACCINE_TYPE1_EFFECTIVENESS
        vaccine_cost = VACCINE_TYPE1_COST
        production_days = VACCINE_TYPE1_PRODUCTION_TIME
        vaccine_name = VACCINE_TYPE1_NAME
    else:
        vaccine_type_selected = 2
        vaccine_effectiveness = VACCINE_TYPE2_EFFECTIVENESS
        vaccine_cost = VACCINE_TYPE2_COST
        production_days = VACCINE_TYPE2_PRODUCTION_TIME
        vaccine_name = VACCINE_TYPE2_NAME

    vaccine_state = VACCINE_PRODUCING
    vaccine_production_start_day = current_day
    vaccine_production_end_day = current_day + production_days

    message_text = (f"{vaccine_name} production started! "
                    f"Will be ready in {production_days} days. "
                    f"Cost: £{vaccine_cost:,} ")
    message_timer = 180
    message_color = con.GREEN

    return True

def update_vacc_status():
    global vaccine_state, vaccine_type_selected, vaccine_effectiveness
    global message_text, message_timer, message_color

    if vaccine_state == VACCINE_PRODUCING and current_day >= vaccine_production_end_day:
        vaccine_state = VACCINE_ACTIVE
        vaccine_name = "Quick Vaccine" if vaccine_type_selected == 1 else "Advanced Vaccine"
        message_text = f"{vaccine_name} is now available and active!"
        message_timer = 180
        message_color = con.GREEN
        print(f"Vaccine active on day {current_day}")
        print("Vaccine active. Type:", vaccine_type_selected)
        print("Effectiveness:", vaccine_effectiveness)

        # Apply vaccine to all agents
        apply_vaccine_to_agents()
        print(f'vacc applied on day {current_day}')

    if vaccine_state == VACCINE_ACTIVE and current_day >= vaccine_production_end_day + 20:
         vaccine_state = VACCINE_INACTIVE

def apply_vaccine_to_agents():
    """Apply the vaccine effect to all susceptible agents"""
    global agentArr, vaccine_effectiveness

    vaccinated_count = 0
    for agent in agentArr:
        if agent.getState() == 'susceptible' and agent.compliant == True:
            # Random chance based on effectiveness
            if random.random() < vaccine_effectiveness:
                agent.set_state('immune')# Vaccinated agents become immune
                print('vacc applied')
                if agent.getState() == 'immune':
                    print('agent been vax')
                    agent.immunity_timer =0
                #agent.update_state()
                vaccinated_count += 1

    print(f"Vaccine applied: {vaccinated_count} agents vaccinated")

    # Show message about vaccination
    global message_text, message_timer, message_color
    message_text = f"Vaccine deployed! {vaccinated_count} agents vaccinated."
    message_timer = 120
    message_color = con.GREEN

def draw_simulation_screen():

    """Draw page where simulation takes place."""
    #global current_speed_mult, hospital_capacity
    # Fill page with background colour
    screen.fill(con.BG)

    pg.display.set_caption("Virus Simulator - Simulation Page")

    pg.draw.rect(screen,con.WHITE,simulation_area,)
    pg.draw.rect(screen, con.BLACK, simulation_area, width=3)
    if lockdown_active:
        draw_zones(screen,simulation_area.left, simulation_area.right, simulation_area.top, simulation_area.bottom)
        #print(f' sim {simulation_area.left}, {simulation_area.right}')
    day_banner.text=(f"Day: {current_day}")
    day_banner.draw()
    key_panel.draw()
    edit_params_panel.draw()
    stats_panel.draw()
    # Draw budget on stats panel
    budget_font = con.FONT_SMALL

    # Format budget with commas
    budget_text = f"Budget: £{current_budget:,}"

    # Change color based on budget level
    if current_budget < MASK_MANDATE_COST:
        budget_colour = con.RED  # Can't afford mandate
    elif current_budget < MASK_MANDATE_COST * 2:
        budget_colour = con.PURPLE  # Low budget warning
    else:
        budget_colour = con.GREEN  # Healthy budget

    budget_surface = budget_font.render(budget_text, True, budget_colour)

    # Position on stats panel
    budget_x = stats_panel.x_pos + 10
    budget_y = stats_panel.y_pos + 40

    screen.blit(budget_surface, (budget_x, budget_y))

    # Show mandate cost
    cost_text = f"Mandate cost: £{MASK_MANDATE_COST:,}"
    cost_surface = budget_font.render(cost_text, True, con.WHITE)
    screen.blit(cost_surface, (budget_x, budget_y + 25))
    lockdown_cost_text = f"Lockdown base cost: £{con.BASE_LOCKDOWN_COST:,}"
    cost_surface = budget_font.render(lockdown_cost_text, True, con.PURPLE)
    screen.blit(cost_surface, (budget_x, budget_y + 50))
    run_simulation_button.draw()
    intervention_panel.draw()



    intervention_text = con.FONT_LARGE.render("Interventions", True, con.WHITE)
    screen.blit(intervention_text, (intervention_panel.x_pos, intervention_panel.y_pos+10))

    lockdown_text = con.FONT_MEDIUM.render("Lockdown", True, con.WHITE)
    screen.blit(lockdown_text, (intervention_panel.x_pos+10, intervention_panel.y_pos+100))

    masks_text = con.FONT_MEDIUM.render("Mask Mandate", True, con.WHITE)
    screen.blit(masks_text, (intervention_panel.x_pos+10, intervention_panel.y_pos+150))

    vaccine_text = con.FONT_MEDIUM.render("Vaccines", True, con.WHITE)
    screen.blit(vaccine_text, (intervention_panel.x_pos+10, intervention_panel.y_pos+200))


    lockdownButton.draw()
    maskButton.draw()

    vaccine1Button.draw()
    vaccine2Button.draw()
    sim_next.draw()

    for slider in SimulationPageSlidersArr:
        mouse_pos = pg.mouse.get_pos()
        mouse = pg.mouse.get_pressed()
        if slider.slider_bar.collidepoint(mouse_pos) and mouse[0]:  # if mouse clicked on slider bar
            slider.move_slider(mouse_pos)  # move slider knob
        slider.render(screen)  # display slider
        slider.display_value(screen)#display slider value

    # for agent in agentArr:
    #
    for agent in agentArr:
        agent.draw(screen)

    draw_message()
#    draw_key(screen, agentArr)
    #
    # pg.display.update()


def update_simulation():
    global current_speed_mult, MASK_COOLDOWN, mask_mandate_active

    current_speed_mult = SimulationPageSlidersArr[0].get_value()

    update_vacc_status()

    if not simulation_running:
        return

    # STEP 1: Move agents
    for agent in agentArr:
        agent.move(simulation_area.left, simulation_area.top,
                   simulation_area.right, simulation_area.bottom,
                   current_speed_mult, lockdown_active)

    # STEP 2: Infection logic
    for i, agent in enumerate(agentArr):
        for other_agent in agentArr[i + 1:]:
            agent.infect(other_agent, mask_mandate_active, MASK_EFFECTIVENESS)
            other_agent.infect(agent, mask_mandate_active, MASK_EFFECTIVENESS)

    state_counts = count_agent_states(agentArr)

    for agent in agentArr:
        agent.update_state()

    # STEP 6: Update the day
    update_day()




def draw_launch_page():
    """Draw the launch page with a start button"""
    # Fill page with background colour
    screen.fill(con.BG)

    # Draw Start Button background
    pg.draw.rect(screen, con.GREEN, launch_button_rect)
    pg.draw.rect(screen, con.BLACK, launch_button_rect, 2)

    # Calculate center of button for triangle
    cx = launch_button_rect.x + launch_button_rect.width // 2
    cy = launch_button_rect.y + launch_button_rect.height // 2
    triangle_size = 70

    # Create triangle points (play symbol)
    points = [
        (cx - triangle_size // 2 - 10, cy - triangle_size),
        (cx - triangle_size // 2 - 10, cy + triangle_size),
        (cx + triangle_size - 10, cy)
    ]

    # Draw triangle
    pg.draw.polygon(screen, con.DARK_GREEN, points)

    # Highlight button on hover
    if launch_button_rect.collidepoint(pg.mouse.get_pos()):
        pg.draw.rect(screen, (0, 180, 0), launch_button_rect, 5)

def draw_menu_page():
    pg.display.set_caption("Virus Simulator -Menu")
    screen.fill(con.BG)
    Button('Virus Simulator', con.title_x, con.title_y, ((3 * con.WIDTH) // 4), (con.HEIGHT // 6), screen, con.TITLE_COLOUR,
           False, True, con.FONT_LARGE).draw() #create heading, using a disabled button
    subtitle = con.FONT_SMALL.render('SELECT AN OPTION BELOW:', True, con.BLACK) #define the subtitle
    subtitle_x = con.WIDTH//2 - subtitle.get_width()//2 #calculate x co-ord of subtitle
    screen.blit(subtitle, (subtitle_x, 230))#display subtitle

    for btn in menuButtonsArr:
        btn.draw()

    saveButton.draw()
    load_virus_box.draw(screen)

    explanation_lines = con.explanation_text.split('\n')
    explanation_x, explanation_y = (con.WIDTH // 2 - 560), (start_y +5)  # Starting position

    instruction_lines = con.instructions_text.split('\n')
    instruction_x, instruction_y = ((con.WIDTH // 2 + 175), start_y+5)

    # Blit each line
    for line in explanation_lines:
        text_surface = con.FONT_SMALL.render(line, True, con.BLACK)
        screen.blit(text_surface, (explanation_x, explanation_y))
        explanation_y += con.FONT_SMALL.get_linesize()  # Move y down for next line

    for line in instruction_lines:
        text_surface = con.FONT_SMALL.render(line, True, con.BLACK)
        screen.blit(text_surface, (instruction_x, instruction_y))
        instruction_y += con.FONT_SMALL.get_linesize()  # Move y down for next line


def draw_custom_virus_page():
    global historic_virus
    pg.display.set_caption("Virus Simulator - Custom Parameters")
    mouse_pos = pg.mouse.get_pos()
    mouse = pg.mouse.get_pressed()
    historic_virus = 0
    screen.fill(con.BG)

    for slider in customSlidersArr:
        if slider.slider_bar.collidepoint(mouse_pos) and mouse[0]:#if mouse clicked on slider bar
            slider.move_slider(mouse_pos)#move slider knob
        slider.render(screen)#display slider
        slider.display_value(screen)#display slider value
    virus_name_box.draw(screen)
    backButton.draw()
    saveButton.draw()
    nextButton.draw()
    Button('CUSTOMISE YOUR PARAMETERS', con.title_x, con.title_y, ((3 * con.WIDTH) // 4), (con.HEIGHT // 6), screen, con.TITLE_COLOUR,
           False, True, con.FONT_LARGE).draw()  # create heading, using a disabled button

def draw_historical_page():
    pg.display.set_caption("Virus Simulator - Historic Virus")
    mouse_pos = pg.mouse.get_pos()
    mouse = pg.mouse.get_pressed()

    screen.fill(con.BG)
    for slider in historicSlidersArr:
        if slider.slider_bar.collidepoint(mouse_pos) and mouse[0]:
            slider.move_slider(mouse_pos)
        slider.render(screen)
        slider.display_value(screen)
    backButton.draw()
    saveButton.draw()
    nextButton.draw()
    Button('SELECT A HISTORIC VIRUS', con.title_x, con.title_y, ((3 * con.WIDTH) // 4), (con.HEIGHT // 6), screen, con.TITLE_COLOUR,
           False, True, con.FONT_LARGE).draw() #display page title
    for btn in historicButtonsArr:
        btn.draw() #display historic virus buttons

#---------------------UI elements for dashboard ------------
dashboard_panel_UI_arr = [
    Button(' ',27,110,244,566,screen,con.PANEL_COLOUR,enabled=False,no_hover=True,font_size=con.FONT_EXTRA_SMALL),
Button(' ',925,125,244,566,screen,con.PANEL_COLOUR,enabled=False,no_hover=True),
Button('INTERACTIVE GRAPH',344,243,512,213,screen,con.PANEL_COLOUR,enabled=False,no_hover=True),
Button('Infections',323,137,157,54,screen,con.PANEL_COLOUR),
Button('Deaths',520,137,157,54,screen,con.PANEL_COLOUR),
Button('Comprehensive',723,137,157,54,screen,con.PANEL_COLOUR),
Button('DASHBOARD',41,0,1101,90,screen,con.PANEL_COLOUR,enabled=False,no_hover=True, font_size=con.FONT_LARGE),
Button('EXPAND',(344),(219+200),84,31,screen,con.RED),
Button('DOWNLOAD PDF',292,623,157,54,screen,con.PANEL_COLOUR,font_size=con.FONT_EXTRA_SMALL),
Button('Train model',(925-84),623,84,31,screen,con.RED)
]

enter_sim_to_train = textbox.TextBox(x=con.WIDTH // 2 - 200, y=con.HEIGHT - 60, width=400, height=50)


def draw_dashboard_page():
    global results
    pg.display.set_caption("Virus Simulator - Dashboard")
    mouse_pos = pg.mouse.get_pos()
    mouse = pg.mouse.get_pressed()

    screen.fill(con.BG)
    for element in dashboard_panel_UI_arr:
        element.draw()


        # Display simulation name
        if current_simulation_name:
            title_font = pg.font.SysFont(None, 36)
            title_text = title_font.render(f"Results for: {current_simulation_name}", True, con.WHITE)
            screen.blit(title_text, (50, 50))

    if horizon_slider.slider_bar.collidepoint(mouse_pos) and mouse[0]:
        horizon_slider.move_slider(mouse_pos)
    horizon_slider.render(screen)
    horizon_slider.display_value(screen)

    text = "AR(1) prediction: "
    text_surface = con.FONT_SMALL.render(text, True, con.WHITE)
    screen.blit(text_surface, (927, 160))

    enter_sim_to_train.draw(screen)

#---------------------UI elements for dashboard ------------


pause_page_buttons_arr = [Button('SIMULATION PAUSED',78,19, 1045,128,screen,con.PANEL_COLOUR,enabled=False,no_hover=True),
Button('CONTINUE',446,171, 298,129,screen,con.PANEL_COLOUR),
Button('RESTART',446,362, 298,129,screen,con.PANEL_COLOUR),
Button('QUIT',446,554, 298,129,screen,con.PANEL_COLOUR)
]

def draw_pause_page():
    pg.display.set_caption("Virus Simulator - PAUSED")

    screen.fill(con.BG)
    for button in pause_page_buttons_arr:
        button.draw()





#current_speed_mult = SimulationPageSlidersArr[0].get_value()

def count_agent_states(agentArr):
    """count how many agents in each state"""
    counts = {

        'infected': 0,
        'susceptible': 0,
        'immune': 0,
        'dead': 0,
       # 'hospitalised': 0,
    }
    for agent in agentArr:
        if agent.state in counts: #validation, ensures agent state is valid
            counts[agent.state] += 1
        #return current value of states
    return {
        'infected': counts['infected'],
       # 'hospitalised': counts['hospitalised'],
        'deaths': counts['dead'],
        'recovered': counts['immune']
    }

def draw_key(screen):
    population = len(agentArr)
    counts = count_agent_states(agentArr)

    susceptible = (
            population
            - counts['infected']
            - counts['recovered']
            - counts['deaths']
    )

    key = [
        ("Susceptible", con.BLUE, susceptible),
        ("Infected", con.RED, counts['infected']),
        ("Immune", con.GREEN, counts['recovered']),
        ("Deaths", con.BLACK, counts['deaths'])
     ]
    font = con.FONT_MEDIUM

    for i, (state, colour, value) in enumerate(key):

            y_pos = key_panel.y_pos + i * 30

            # draw circle
            pg.draw.circle(screen, colour, (key_panel.x_pos + 10, y_pos+15), 6)

            # draw text
            text = font.render(f"{state}: {value}", True, colour)
            screen.blit(text, (key_panel.x_pos + 25, y_pos))

def save_current_timestep():
    """save current timestep to DB"""
    global current_simulation_name, virus_name, current_simulation_id, current_day, agentArr, historic_virus
              #validation:
    if not agentArr: #ensure agents exists
        return

    # If historic virus, auto-generate name
    if historic_virus != 0 and not current_simulation_name:
        if historic_virus == 1:
            virus_name = "COVID-19"
        elif historic_virus == 2:
            virus_name = "EBOLA"
        elif historic_virus == 3:
            virus_name = "HIV"
        current_simulation_name = virus_name

    if not current_simulation_name: #if no simulation exists return
        return

    counts = count_agent_states(agentArr)
    current_simulation_id = get_simulation_id_by_name(current_simulation_name)
    # first time a historic virus is run there is no record yet, so create one
    if current_simulation_id is None and historic_virus != 0:
        virus_key = {1: 'COVID-19', 2: 'Ebola', 3: 'HIV'}[historic_virus]
        current_simulation_id = save_historic_simulation(current_simulation_name, virus_dict[virus_key],
                                                         population_size, initial_infected,
                                                         initial_budget, compliance_rate)
    save_timestep_data(
        simulation_id=current_simulation_id,
        timestep=current_day,
        infected=counts['infected'],
        #hospitalised=counts['hospitalised'],
        deaths=counts['deaths'],
        recovered=counts['recovered']
    )

    #print every ten days debug
    if current_day % 10 == 0:
        print(f"Day {current_day}: Saved data for '{current_simulation_name}'")


def update_day():
    global current_day, day_timer, mask_mandate_start_day, mask_mandate_active, last_mask_day
    global message_text, message_timer, message_color
    global current_budget, lockdown_active
    if simulation_running:
        #print(f"\n--- Day {current_day} ---")
        #print(f"Total infected: {state_counts['infected']}")
        # Accumulate time based on speed
        day_timer += 1 * current_speed_mult

        # Check if we've accumulated enough for a new day
        if day_timer >= con.FRAMES_PER_DAY:
            current_day += 1
            day_timer = 0

            # Handle mask mandate duration
            if mask_mandate_active:
                days_active = current_day - mask_mandate_start_day
                if days_active >= MASK_DURATION:
                    mask_mandate_active = False
                    #mask_mandate_timer = 0
                    print(f"Mask mandate ended on day {current_day}")
                    message_text = f"Mask mandate ended on day {current_day}"
                    message_timer = 120
                    message_color = con.GREEN

            if lockdown_active:
                counts = count_agent_states(agentArr)

                infected = counts['infected']
                #calculate lockdown cost based on no of infected agents
                lockdown_cost = con.BASE_LOCKDOWN_COST + (infected * con.COST_PER_INFECTED)

                current_budget -= lockdown_cost

            # Save data for this timestep
            save_current_timestep()

            # Print progress
            if current_day % 10 == 0:
                print(f"Day {current_day} @ {current_speed_mult}x speed")


def handle_active_interventions_on_exit():
    #global to get current states and start days
    global lockdown_active, lockdown_start_day, mask_mandate_active, mask_mandate_start_day, vaccine_state, vaccine_start_day, vaccine_type_selected
    global current_simulation_id

    #retrieve simulation id
    current_simulation_id = get_simulation_id_by_name(current_simulation_name)

    if lockdown_active: #check if active lockdown
        #save lockdown to db, end on current day
        save_intervention(current_simulation_id, 'l',lockdown_start_day, current_day)
        #no longer active
        lockdown_active = False

    if mask_mandate_active:
        # save masks to db, end on current day
        save_intervention(current_simulation_id, 'm',mask_mandate_start_day, current_day)
        # no longer active
        mask_mandate_active = False

    if vaccine_state == 2:
        if vaccine_type_selected == 1:
        # save vaccine to db, end on current day
            save_intervention(current_simulation_id, 'v1',vaccine_start_day, current_day)
        else:
            # save vaccine to db, end on current day
            save_intervention(current_simulation_id, 'v2', vaccine_start_day, current_day)
        # no longer active
        vaccine_state = 0

policy_saved = False

#-----------------------------loop-----------------------------------------


while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            if current_simulation_id:
                clear_simulation_results(current_simulation_id)
                print(f"Cleared results for simulation ID: {current_simulation_id}")
            running = False

        if current_page == 'custom_virus':
            virus_name_box.handle_event(event)
        if current_page == 'menu_page':
            load_virus_box.handle_event(event)
        if current_page == 'dashboard_page':
            enter_sim_to_train.handle_event(event)

        if event.type == pg.MOUSEBUTTONDOWN:

            # ---------------- LAUNCH PAGE ----------------
            if current_page == 'launch_page':
                if launch_button_rect.collidepoint(event.pos):
                    current_page = 'menu_page'
            # ---------------- MENU PAGE ----------------
            elif current_page == 'menu_page':
                historic_virus = 0
                if saveButton.check_click(event):
                    user_text = load_virus_box.text

                    if user_text == "":  # validation
                        print("Cannot save empty input")
                    else:
                        sim_name = user_text
                        # print("Saved to database:", user_text)
                        #load_virus_box.text = ""  # clear text
                for btn in menuButtonsArr:
                    if btn.check_click(event):
                        if btn.text == 'CUSTOM VIRUS':
                            sim_name = None  # Clear sim_name when starting custom virus
                            nextButton.enabled = False
                            current_page = 'custom_virus'
                        elif btn.text == 'HISTORIC VIRUS':
                            sim_name = None  # Clear sim_name when starting historic virus
                            nextButton.enabled = False
                            current_page ='historical_virus'
                        elif btn.text == 'LOAD SIMULATION':
                            # Get the simulation name from the text box
                            loaded_sim_name = load_virus_box.text.strip()
                            if loaded_sim_name:  # Only proceed if name isn't empty
                                current_simulation_name = loaded_sim_name #store as current
                                print(f"Attempting to load simulation: {loaded_sim_name}")

                                # Load the simulation parameters
                                sim_params = load_simulation_params(loaded_sim_name)

                                if sim_params:  # If simulation found
                                    sim_name = loaded_sim_name  # Store the name for later use
                                    population_size = sim_params['population_size']
                                    initial_infected = sim_params['initial_infected']
                                    initial_budget = sim_params['budget']
                                    current_budget = initial_budget
                                    compliance_rate = sim_params['compliance_rate']
                                    historic_virus = 0 #reset flag


                                    print(f"Loaded: population={population_size}, initial_infected={initial_infected}, Compliance {compliance_rate}")
                                    current_page = 'simulation_page'
                                else:
                                    print(f"Simulation '{loaded_sim_name}' not found in database!")
                                    #show an error message to the user
                            else:
                                print("Please enter a simulation name first")
            # ---------------- HISTORICAL VIRUS PAGE ----------------
            elif current_page =='historical_virus':
                #nextButton.enabled = False
                for button in historicButtonsArr:
                        if button.check_click(event):
                            if button.text == 'COVID-19':
                                print('simulating COVID-19')
                                historic_virus =1
                            if button.text == 'EBOLA':
                                print('simulating EBOLA')
                                historic_virus = 2
                            if button.text == 'HIV':
                                print('simulating HIV')
                                historic_virus = 3
                if saveButton.check_click(event):
                    nextButton.enabled = True
                    print('saved')

                if nextButton.check_click(event):
                    previous_page = current_page
                    population_size = historicSlidersArr[0].get_value()
                    initial_infected = historicSlidersArr[1].get_value()
                    # SET BUDGET FROM HISTORIC SLIDER
                    current_budget = historicSlidersArr[2].get_value()  # Budget slider at index 2
                    compliance_rate = historicSlidersArr[3].get_value()
                    initial_budget = current_budget
                    current_page = 'simulation_page'
                elif backButton.check_click(event):

                    current_page = 'menu_page'
            # ---------------- CUSTOM VIRUS PAGE ----------------
            elif current_page == 'custom_virus':


                    #virus_name_box.handle_event(event)

                    if backButton.check_click(event):
                        current_page = 'menu_page'
                    if saveButton.check_click(event):
                        user_text = virus_name_box.text.strip()

                        if user_text == "":#validation
                            print("Cannot save empty input")
                        else:

                           # print("Saved to database:", user_text)
                            virus_name_box.text = ""#clear text
                            nextButton.enabled = True
                    if nextButton.check_click(event):
                        #sim_duration = customSlidersArr[5].get_value()
                       #insert_test_input(user_text)
                        previous_page = current_page
                        save_simulation(user_text,customSlidersArr)
                        current_simulation_name = user_text #store name of sim
                        population_size = customSlidersArr[0].get_value()
                        initial_infected = customSlidersArr[1].get_value()
                        # SET BUDGET FROM CUSTOM SLIDER
                        current_budget = customSlidersArr[4].get_value()  # Budget slider at index 4
                        compliance_rate = customSlidersArr[7].get_value()
                        initial_budget = current_budget
                        current_page = 'simulation_page'
            # ---------------- SIMULATION PAGE ----------------
            elif current_page == 'simulation_page':
               # draw_simulation_screen()
                previous_page = current_page  # store page before pause
                lockdownButton.enabled = simulation_running
                maskButton.enabled = simulation_running
                vaccine1Button.enabled = simulation_running
                vaccine2Button.enabled = simulation_running
                if run_simulation_button.check_click(event):

                    if not simulation_running:

                        if len(agentArr) == 0:
                            #global current_day, day_timer

                            current_day = 0
                            day_timer = 0


                            # then initialise agents
                            if sim_name:  # LOADING A SAVED SIMULATION
                                print(f'LOADING SAVED SIMULATION: {sim_name}')
                                print(f'Population: {population_size}, Initial infected: {initial_infected}, Compliance: {compliance_rate}')

                                agentArr = agents.initialise_population(
                                    population_size,
                                    initial_infected,
                                    compliance_rate,
                                    x_min=simulation_area.left,
                                    y_min=simulation_area.top,
                                    x_max=simulation_area.right,
                                    y_max=simulation_area.bottom,
                                    sim_name=sim_name  # This will load agent parameters from DB
                                )

                            elif historic_virus != 0:  # HISTORIC VIRUS SIMULATION
                                print('LOADING HISTORIC VIRUS SIMULATION')
                                agentArr = agents.initialise_population(
                                    population_size,
                                    initial_infected,
                                    compliance_rate,
                                    x_min=simulation_area.left,
                                    y_min=simulation_area.top,
                                    x_max=simulation_area.right,
                                    y_max=simulation_area.bottom
                                )

                                # Apply historic virus parameters
                                if historic_virus == 1:
                                    virus_name = 'COVID-19'
                                elif historic_virus == 2:
                                    virus_name = 'Ebola'
                                elif historic_virus == 3:
                                    virus_name = 'HIV'

                                print(f'Applying {virus_name} parameters')
                                for agent in agentArr:
                                    agent.set_historic_param(virus_name, virus_dict)

                            else:  # CUSTOM VIRUS SIMULATION
                                print('LOADING CUSTOM VIRUS SIMULATION')
                                agentArr = agents.initialise_population(
                                    population_size,
                                    initial_infected,
                                    compliance_rate,
                                    x_min=simulation_area.left,
                                    y_min=simulation_area.top,
                                    x_max=simulation_area.right,
                                    y_max=simulation_area.bottom
                                )

                                print('Applying custom parameters')
                                for agent in agentArr:
                                    agent.set_custom_param(customSlidersArr)

                            # Toggle simulation state
                        simulation_running = not simulation_running

                        lockdownButton.enabled = simulation_running
                        maskButton.enabled = simulation_running
                        vaccine1Button.enabled = simulation_running
                        vaccine2Button.enabled = simulation_running

                        if simulation_running:
                            print('RUNNING SIMULATION')

                            if len(agentArr) > 0: #validation only sim if agents created
                                agentArr[0].display_vals()
                                print('SIMULATION start')
                            #if current_day>= sim_duration:
                             #   simulation_running = False
                                #print('SIMULATION DONE')
                    else:
                        current_page = 'pause_page'
                        print('SIMULATION pause')
                #--------------------------lockdown-------------------------
                if lockdownButton.check_click(event):
                    if not lockdown_active:
                        if current_budget >= con.BASE_LOCKDOWN_COST:
                            lockdown_active = True
                            lockdown_start_day = current_day
                            message_text = (f"Lockdown started on day {current_day}, "
                                            f"Cost: £{con.BASE_LOCKDOWN_COST:,} | Budget left: £{current_budget:,}")
                            message_timer = 120  # 2 seconds at 60fps
                            message_color = con.GREEN
                            # for agent in agentArr:
                            #     agent.assign_zone()
                            print('imposing lockdown')
                        else:
                            # Insufficient budget message
                            message_text = f"Insufficient budget! Need £{con.BASE_LOCKDOWN_COST - current_budget:,} more"
                            message_timer = 120
                            message_color = con.RED
                            print(f'Cannot start lockdown: insufficient budget (£{current_budget:,} remaining)')
                    else:
                        lockdown_active = False
                        lockdown_end_day = current_day

                        message_text = f"Lockdown ended on day {current_day}"
                        message_color = con.GREEN
                        message_timer = 120
                        if current_simulation_name:
                            print('save lockdown to db')
                            current_simulation_id = get_simulation_id_by_name(current_simulation_name)  # get id
                            save_intervention(current_simulation_id, 'l', lockdown_start_day, lockdown_end_day)  # save to db
                    #----------------------masks------------------------------------
                if maskButton.check_click(event):
                    if not mask_mandate_active:
                        if current_day - last_mask_day >=MASK_COOLDOWN: #ensure not spamming intervention
                            if current_budget >= MASK_MANDATE_COST: #ensure enough funds
                                current_budget -= MASK_MANDATE_COST #deduct funds
                                #activate
                                mask_mandate_active = True
                                mask_mandate_start_day = current_day #store start date
                                last_mask_day = current_day #increment end day each day

                                if current_simulation_name:
                                    current_simulation_id = get_simulation_id_by_name(current_simulation_name) #get id
                                    mask_end_day = current_day + MASK_DURATION       #m for masks
                                    save_intervention(current_simulation_id,'m', current_day, mask_end_day) #save to db

                                print(f'mask mandate started on day {current_day}') #debug
                                #output on-screen feedback to user
                                message_text = (f"Mask mandate started on day {current_day}, "
                                                f"Cost: £{MASK_MANDATE_COST:,} | Budget left: £{current_budget:,}")
                                message_timer = 120  # 2 seconds at 60fps
                                message_color = con.GREEN
                            else:
                                # Insufficient budget message
                                message_text = f"Insufficient budget! Need £{MASK_MANDATE_COST - current_budget:,} more"
                                message_timer = 120
                                message_color = con.RED
                                print(f'Cannot start mandate: insufficient budget (£{current_budget:,} remaining)')
                        else:
                            days_to_wait = MASK_COOLDOWN- (current_day-last_mask_day)
                            print(f' cannot start mask mandate, wait {days_to_wait} days')
                            message_text = f"Wait {days_to_wait} more days!"
                            message_timer = 60  # 1 second
                            message_color = con.RED
                    else:
                        print(f'mask mandate active, cannot apply')
                        message_text = "Mask already active!"
                        message_timer = 45  # 0.75 seconds
                        message_color = con.RED
#--------------------------vaccine----------------------------------------------------------

                if vaccine1Button.check_click(event):
                    if vaccine_state == VACCINE_INACTIVE:
                        if current_budget >=VACCINE_TYPE1_COST:
                            vaccine_type_selected = 1
                            start_vaccine_production(vaccine_type_selected) #produce selected virus
                            message_text = "Quick Vaccine selected"
                            message_timer = 90
                            message_color = con.GREEN
                            print('creating vaccine1')
                            save_intervention(current_simulation_id, 'v1', current_day+VACCINE_TYPE1_PRODUCTION_TIME,
                                              current_day+VACCINE_TYPE1_PRODUCTION_TIME+20)  # save to db
                        else:
                            message_text = f"Insufficient budget! Need £{VACCINE_TYPE1_COST - current_budget:,} more"
                    elif vaccine_state == VACCINE_PRODUCING:
                        message_text = "Cannot change vaccine type once production has started"
                        message_timer = 90
                        message_color = con.RED

                    elif vaccine_state == VACCINE_ACTIVE:
                        message_text =" vaccine is already active!"
                        message_timer = 60
                        message_color = con.RED

                if vaccine2Button.check_click(event):
                    if current_budget >=VACCINE_TYPE2_COST:
                        if vaccine_state == VACCINE_INACTIVE:
                            vaccine_type_selected = 2
                            start_vaccine_production(vaccine_type_selected)  # produce selected virus
                            message_text = "Advanced Vaccine selected"
                            message_timer = 90
                            message_color = con.GREEN
                            print('creating vaccine2')
                            save_intervention(current_simulation_id, 'v2', current_day + VACCINE_TYPE2_PRODUCTION_TIME,
                                              current_day + VACCINE_TYPE2_PRODUCTION_TIME + 20)
                        else:
                            message_text = f"Insufficient budget! Need £{VACCINE_TYPE2_COST - current_budget:,} more"
                    elif vaccine_state == VACCINE_PRODUCING:
                        message_text = "Cannot change vaccine type once production has started"
                        message_timer = 90
                        message_color = con.RED
                    elif vaccine_state == VACCINE_ACTIVE:
                        message_text =" vaccine is already active!"
                        message_timer = 60
                        message_color = con.RED
#----------------------------------simulation page next button----------------------------
                if sim_next.check_click(event) and not simulation_running:
                    if current_simulation_name:
                        current_simulation_id = get_simulation_id_by_name(current_simulation_name)
                        #get results:
                        #global results
                        fetched_results = get_simulation_results(current_simulation_id)

                        if fetched_results:
                            results = fetched_results
                            sim_duration = len(results)
                            print(f"Loaded {sim_duration} timesteps for dashboard")
                            print(f"Simulation ran for {sim_duration} days")
                            if sim_duration > 0:
                                print(f"First day: {results[0]}")
                                print(f"Last day: {results[-1]}")
                                #print(f"Loaded {len(results)} timesteps for dashboard")



                    else:
                        print("No results found for this simulation")
                        results = []  # Empty list to avoid errors
                    handle_active_interventions_on_exit()
                    results = get_simulation_results(current_simulation_id)
                    current_page = 'dashboard_page'


    # ---------------- DASHBOARD PAGE ----------------
            elif current_page == 'dashboard_page':
                handle_active_interventions_on_exit()
                #draw_dashboard_page()
                #results = get_simulation_results(current_simulation_id)

                #enter_sim_to_train.handle_event(event)
                simulation_name = enter_sim_to_train.text
                print(simulation_name)

                if dashboard_panel_UI_arr[3].check_click(event):
                    current_graph = 'infected'
                if dashboard_panel_UI_arr[4].check_click(event):
                    current_graph = 'dead'
                if dashboard_panel_UI_arr[5].check_click(event):
                    current_graph = 'all'
                if dashboard_panel_UI_arr[8].check_click(event):
                    timesteps = [r[0] for r in results]
                    infected = [r[1] for r in results]
                    dead = [r[2] for r in results]
                    immune = [r[3] for r in results]
                    save_graph_pdf(get_simulation_id_by_name(simulation_name), timesteps, infected, dead, immune)
                    #save_simulation_graph_pdf(get_simulation_id_by_name(simulation_name), filename="simulation_graph.pdf")
                if dashboard_panel_UI_arr[9].check_click(event):
                    print('training')
                    simulation_name = enter_sim_to_train.text
                    train_simulation_id = get_simulation_id_by_name(simulation_name)
                    print(train_simulation_id)
                    results_training = get_simulation_results(train_simulation_id) if train_simulation_id else []
                    if not results_training: #validation: name must match a simulation with results
                        print(f"No results found for '{simulation_name}', cannot train")
                        continue
                    infected_training = [r[1] for r in results_training]
                    lockdowns = get_lockdown_actions(train_simulation_id, len(infected_training))
                    population = (load_simulation_params(simulation_name)['population_size'])
                    for _ in range(10000):
                        rl.train_from_results(Q, infected_training, lockdowns, population)

                    policy = rl.derive_policy(Q)
                    if policy_saved == False:
                        save_policy(train_simulation_id, policy)
                        policy_saved = True
                    print("Learned policy:\n")

                    for state in policy:
                        if policy[state] == 1:
                            print(state, "->", policy[state])

                    draw_policy = True


    # ---------------- PAUSE PAGE ----------------
            elif current_page == 'pause_page':
                for button in pause_page_buttons_arr:
                    if button.check_click(event):
                        if button.text == 'QUIT':
                            clear_simulation_results(current_simulation_id)
                            handle_active_interventions_on_exit()
                            running = False
                        if button.text == 'CONTINUE':
                            simulation_running = False
                            current_page = previous_page
                        if button.text == 'RESTART':
                            clear_simulation_results(current_simulation_id)
                            handle_active_interventions_on_exit()

                            # FULL RESET
                            historic_virus = 0
                            current_budget = initial_budget
                            agentArr = []
                            current_simulation_name = None
                            sim_name = None
                            current_day = 0
                            day_timer = 0
                            simulation_running = False

                            current_page = 'launch_page'



    # Draw current page
    if current_page == 'launch_page':
        draw_launch_page()
    elif current_page == 'menu_page':
        draw_menu_page()
    elif current_page == 'custom_virus':
        draw_custom_virus_page()
    elif current_page == 'historical_virus':
        draw_historical_page()
    elif current_page == 'simulation_page':
        update_simulation()
        draw_simulation_screen()
        draw_key(screen)
        update_day()
        # Update message timer
        if message_timer > 0:
            message_timer -= 1
        #print(current_day)
    elif current_page == 'dashboard_page':
        draw_dashboard_page()
        timesteps = [r[0] for r in results]
        infected = [r[1] for r in results]
        dead = [r[2] for r in results]
        immune = [r[3] for r in results]

        #save_graph_pdf(get_simulation_id_by_name(simulation_name), timesteps, infected, dead, immune)
        #print(timesteps, infected)
        #linear_regression(timesteps, infected, horizon_slider.get_value())
        prediction = ar1_prediction(infected, horizon_slider.get_value(), population_size)
        text = f"{prediction} infections in {horizon_slider.get_value()} days"
        text_surface = con.FONT_SMALL.render(text, True, con.WHITE)
        screen.blit(text_surface, (927, 180))
        display_stats(current_simulation_id, timesteps, infected, dead, immune, screen)
        graph_surface = create_graph_surface(current_simulation_id,timesteps, infected, dead, immune, current_graph)
        if draw_policy == True:
            rl.render_policy_surface(policy,screen)

        screen.blit(graph_surface, (344, 243))
    elif current_page == 'pause_page':
        draw_pause_page()
    pg.display.update()
    clock.tick(60*current_speed_mult)



pg.quit()
#sys.exit()