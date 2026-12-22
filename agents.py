import random
import math
import constants as con
import pygame as pg
from database import load_agent_params
from zones import get_zone_lefts, get_zone_width, initialise_zones


# screen = pg.display.set_mode((con.WIDTH, con.HEIGHT))
# pg.display.set_caption('Virus Simulator')
# clock = pg.time.Clock()
# sim_name = None


class Agent:
    def __init__(
            self,
            id: int,
            state: str,
            # compliant: bool = True,
            x: float,
            y: float,
            sim_name: str = None,  # name of sim being loaded
            infection_timer: int = 0,
            speed: float = 1.0,
            infection_radius: float = 15,
            infection_probability: float = 0.8,
            compliant: bool = True,
            immunity_timer: int = 0,
            death_rate: float = 0.5,
            immunity_rate: float = 0.5,
            historic: bool = False,
            infection_length: int = 2000,
            immunity_duration: int = 20,
            # hospital_timer: int = 0,
            # hospitalisation_rate: float = 0.3,  #  chance of being hospitalised when infected
            # hospitalisation_duration: int = 100,  #  how long they stay hospitalised

    ):

        # self.hospital_checked = False
        # Load parameters from a simulation if provided
        if sim_name:
            params_dict = load_agent_params(sim_name)
            if params_dict:
                self.infection_probability = params_dict["infection_probability"]
                self.death_rate = params_dict["death_rate"]
                self.infection_length = params_dict["infection_duration"] * con.FRAMES_PER_DAY
                self.immunity_duration = params_dict["immunity_period"] * con.FRAMES_PER_DAY
                # print('loaded parameters')
                # self.hospital_capacity = params_dict["hospital_capacity"]
                # self.hospital_recovery_rate = params_dict["hospital_efficacy"] /100
                # self.hospitalisation_duration = params_dict["hospital_duration"]
                # self.hospitalisation_rate = params_dict["hospitalisation_rate"]
                # print("Loaded hospitalisation rate:", self.hospitalisation_rate)

        else:
            self.infection_length = infection_length * con.FRAMES_PER_DAY
            self.immunity_duration = immunity_duration * con.FRAMES_PER_DAY
            self.death_rate = death_rate
            self.infection_probability = infection_probability
        # self.hospitalisation_rate = hospitalisation_rate
        # self.hospitalisation_duration = hospitalisation_duration
        # self.hospital_recovery_rate: float = self.immunity_rate * 0.8  # chance of recovering in hospital

        self.id = id  # unique id of each agent
        self.state = state  # e.g. "susceptible", "infected", "immune", "dead"
        # self.compliant = compliant#is agent compliant?
        self.x = x  # xpos of agent
        self.y = y  # ypos of agent
        self.infection_timer = 0  # track time since infection
        self.speed = speed  # speed of agent
        self.infection_radius = infection_radius  # infection proximity range
        self.radius = 4  # radius of agent
        angle = random.uniform(0, 2 * math.pi)  # angle of movement
        self.vx = math.cos(angle) * self.speed  # velocity in x direction
        self.vy = math.sin(angle) * self.speed  # velocity in y direction
        self.immunity_rate = immunity_rate

        self.compliant = compliant
        self.immunity_timer = immunity_timer
        # self.hospital_timer = hospital_timer

        self.historic = historic
        self.zone = None
        self.zone_left = None
        self.zone_right = None
        # self.hospitalisation_rate = hospitalisation_rate
        # self.hospitalisation_duration = hospitalisation_duration

    # self.sim_name = sim_name
    # -------------------- METHODS --------------------

    def move(self, sim_left: int, sim_top: int, sim_right: int, sim_bottom: int, speed_mult, lockdown_active):
        """Random movement unless dead. or lockdown"""
        if self.state == "dead":
            return

        # small random changes, not full reset
        self.vx += random.uniform(-0.2, 0.2)
        self.vy += random.uniform(-0.2, 0.2)

        # normalise speed
        mag = math.hypot(self.vx, self.vy)
        if mag != 0:
            self.vx = (self.vx / mag) * self.speed * speed_mult
            self.vy = (self.vy / mag) * self.speed * speed_mult

        actual_speed = self.speed
        if lockdown_active and self.zone_left is not None:
            # slow speed
            actual_speed *= 0.3

        # apply speed multiplier
        self.vx *= actual_speed / self.speed * speed_mult
        self.vy *= actual_speed / self.speed * speed_mult

        #move agent
        self.x += self.vx
        self.y += self.vy

        actual_speed = self.speed
        if lockdown_active and self.zone_left is not None and self.compliant == True:
            #slow speed
            #actual_speed *= 0.3
            self.x = max(self.zone_left + self.radius, min(self.x, self.zone_right - self.radius))
            #.y = max(self.sim_top + self.radius, min(self.y, self.zone_bottom - self.radius))

        # make sure all four exist
        if not all([self.zone_left, self.zone_right]):
            print(f"Agent {self.id} missing zone info!")

        # -------boundary handling --------
        if lockdown_active and self.zone_left is not None and self.compliant == True:
            if self.x - self.radius <self.zone_left: #check if out of zone
                self.x = self.zone_left + self.radius #put into zone
                self.vx *= -1 #bounce at boundary
            elif self.x + self.radius > self.zone_right: #check if out of zone
                self.x = self.zone_right - self.radius #put into zone
                self.vx *= -1 #bounca ar boundary

        else:
            # left boundary
            if self.x - self.radius < sim_left:
                self.x = sim_left + self.radius
                self.vx *= -1
            # right boundary
            elif self.x + self.radius > sim_right:
                self.x = sim_right - self.radius
                self.vx *= -1
        # top boundary
        if self.y - self.radius < sim_top:
            self.y = sim_top + self.radius
            self.vy *= -1
        # bottom boundary
        elif self.y + self.radius > sim_bottom:
            self.y = sim_bottom - self.radius
            self.vy *= -1

    # #agents can only request the hospital
    # def needs_hospital(self,current_day):
    #     """
    #          Returns True at start of infection if the agent requires hospital.
    #          """
    #     if self.state != 'infected':
    #         return False
    #
    #
    #     print("Checking hospital for", self.id, "state:", self.state)
    #     if self.state == "infected":
    #         if not hasattr(self, 'hospital_checked'):
    #             self.hospital_checked = True
    #             need = random.random() < self.hospitalisation_rate
    #             if need:
    #                 print(f"Agent {self.id} needs hospitalisation on day {current_day}")
    #                 return need
    #     return False

    def assign_zone(self):
        """assign agent zone based on x pos"""
        zone_lefts = get_zone_lefts()
        zone_width = get_zone_width()

        for i, left in enumerate(zone_lefts):
            right = left + zone_width
            if left<=self.x<right:
                self.zone_index = i
                self.zone_left = left
                self.zone_right = right
                return

        print(f"Agent {self.id} FAILED zone assignment x={self.x}")

    def update_state(self):
        """update infection timer, handle recovery"""
        # ------infected------------
        if self.state == "infected":
            # print("Agent infected, checking hospitalisation")
            # print("Before:", self.state)
            # #self.state = "hospitalised"
            # print("After:", self.state)
            self.infection_timer += 1
            self.speed = 0.5  # change all stay slow

            if self.infection_timer > self.infection_length:
                if random.random() < self.death_rate:
                    self.state = "dead"
                    self.speed = 0
                    print(f"Agent {self.id} died after {self.infection_timer} days")
                else:
                    self.state = 'immune'
                    self.immunity_timer = 0
                    self.speed = 1
                    print(f"Agent {self.id} became immune after {self.infection_timer // con.FRAMES_PER_DAY} days")
                return



        # ------immune----------
        elif self.state == "immune":
            #print(f"Agent {self.id} immune | timer={self.immunity_timer} | duration={self.immunity_duration}")
            self.speed = 1
            self.immunity_timer += 1

            # mutation
            if self.immunity_timer > self.immunity_duration:
                self.state = 'susceptible'
                self.speed = 1
                print(f"Agent {self.id} is now susceptible again")
                # if hasattr(self, 'hospital_decision_made'):
                #     delattr(self, 'hospital_decision_made')
                #     print(f"Agent {self.id} now susceptible again, reset hospital flag")
                return

        # -------susceptible--------
        elif self.state == "susceptible":
            self.speed = 1
            # if hasattr(self, 'hospital_decision_made'):
            #     delattr(self, 'hospital_decision_made')

        # ---------dead-------------
        elif self.state == "dead":
            self.speed = 0

    def draw(self, screen):
        """draw agent"""
        # control colour based on state
        if self.state == "infected":
            colour = con.RED
        elif self.state == "immune":
            colour = con.GREEN
        elif self.state == "dead":
            colour = con.BLACK
        elif self.state == "susceptible":
            colour = con.BLUE
        # elif self.state == "hospitalised":
        #     colour = con.PURPLE
        # render agent
        pg.draw.circle(screen, colour, (int(self.x), int(self.y)), self.radius)

    def set_historic_param(self, virus_name, virus_dict):  # sets historical parameters
        virus_data = virus_dict[virus_name]  # dictionary of virus table
        # retrieve parameters from data base
        self.infection_probability = virus_data["infection_rate"]
        self.death_rate = virus_data["mortality_rate"]
        self.immunity_duration = virus_data["immunity_duration"] * con.FRAMES_PER_DAY
        self.immunity_rate = virus_data["immunity_rate"]
        self.infection_length = virus_data["infection_timer"] * con.FRAMES_PER_DAY

        # print for debugging
        print(f"infection_rate={self.infection_probability}, "
              f"mortality_rate={self.death_rate}, "
              f"infection_length={self.infection_length}, "
              f"immunity_duration={self.immunity_timer}, "
              f"immunity_rate={self.immunity_rate}>")

    def set_custom_param(self, customSlidersArr):
        # read values from sliders and returns parameters to use
        self.population_size = customSlidersArr[0].get_value()
        self.initial_infected = customSlidersArr[1].get_value()
        self.infection_probability = customSlidersArr[2].get_value()
        self.death_rate = customSlidersArr[3].get_value()
        # sliders are in days but timers count frames, so convert
        self.immunity_duration = customSlidersArr[5].get_value() * con.FRAMES_PER_DAY
        self.infection_length = customSlidersArr[6].get_value() * con.FRAMES_PER_DAY
        #  self.hospitalisation_duration = customSlidersArr[8].get_value()  # Hospital Stay (Days)
        # self.hospital_recovery_rate = customSlidersArr[9].get_value() / 100.0  # Hospital Efficacy (%)
        print('using custom parameters')  # debugging

    # print(f"DEBUG: hospitalisation_duration = {self.hospitalisation_duration}")
    # print(f"DEBUG: hospital_recovery_rate = {self.hospital_recovery_rate}")

    def display_vals(self):
        print(f'''
        {self.infection_probability} +
        {self.compliant}+
        {self.death_rate}+
        {self.immunity_rate}+ 
        {self.infection_length}+
        {self.immunity_duration} ''')

    # --------get methods---------------
    def getPopulationSize(self):
        return self.population_size

    def getInitialInfected(self):
        return self.initial_infected

    def getState(self):
        return self.state

    # -----set methods-------------------:

    def set_id(self, id):
        self.id = id

    def set_state(self, state):
        self.state = state
        if state == 'immune':
            self.immunity_timer = 0  # Reset the timer when becoming immune
        print(f"Agent {self.id} set state to {state}")

    def set_compliant(self, compliant):
        self.compliant = compliant

    def set_x(self, x):
        self.x = x

    def set_y(self, y):
        self.y = y

    def check_proximity(self, other_agent):
        xdist = abs(self.x - other_agent.x)  # find x distance between 2 agents
        ydist = abs(self.y - other_agent.y)  # find y distance between 2 agents
        distance = math.sqrt(xdist ** 2 + ydist ** 2)  # calculate magnitude of distance
        return distance

    def infect(self, other_agent, mask_mandate_active, MASK_EFFECTIVENESS):
        if self.state != "infected":  # agent must be infected to infect
            return
        if other_agent.state != "susceptible":  # agent must be susceptible to be infected
            return

        if mask_mandate_active: #if mask mandate imposed
            if other_agent.compliant: #ensure affects agent to be infected
                self.infection_probability *= (1 - MASK_EFFECTIVENESS) #decrease infection probability

        if self.check_proximity(other_agent) <= self.infection_radius:  # if distance within infection radius
            if random.random() < self.infection_probability:  # generate randum number
                other_agent.state = "infected"  # infect susceptible agent
                # other_agent.update_state()#update agent state
                print(f"Agent {other_agent.id} infected by {self.id}")  # Debug

    # def load_params(self):
    #     agent_params_dict = load_agent_params(sim_name)


# -----------initialise population func--------

def initialise_population(
        population_size: int,
        initial_infected: int,
        compliance_rate: float,
        x_min,
        y_min,
        x_max,
        y_max,
        sim_name: str = None
):
    """
    Creates a list of Agent objects,
    randomly placed on the screen,
    with a fixed number initially infected.
    """

    populationArr = []

    #calculate zones


    for i in range(population_size):  # iterate through populationArr
        #  assign Random initial position to each agent
        x = random.uniform(x_min, x_max)
        y = random.uniform(y_min, y_max)

        agent = Agent(
            id=i,
            x=x,
            y=y,
            state='susceptible',
            sim_name=sim_name  # if provided, parameters will load
        )

        populationArr.append(agent)

    # Randomly select agents to be initially infected
    infected_agents = random.sample(populationArr, initial_infected)
    for agent in infected_agents:
        agent.state = "infected"
        agent.infection_timer = 0

    for agent in populationArr:
        agent.compliant = random.random() < compliance_rate
        print(f'Agent {agent.id} compliant is {agent.compliant}')

    initialise_zones(264,936)
    for agent in populationArr:
        agent.assign_zone()
        #print(f'zone assigned, {agent.id} has {agent.zone_left}')


    return populationArr
