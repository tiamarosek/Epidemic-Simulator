import pygame as pg
import constants as con


zone_width = 0
zone_lefts = []

def initialise_zones(sim_left, sim_right, zone_count=3):
    """calculate zone positions before sim starts"""
    global zone_lefts, zone_width
    sim_width = sim_right - sim_left  # calculate width
    zone_width = sim_width // zone_count  # calculate zone width
    zone_lefts = [sim_left + i * zone_width for i in range(zone_count)]  # create a tuple of zone lefts


def draw_zones(screen, sim_left, sim_right, sim_top, sim_bottom):
    global zone_lefts, zone_width #update global using dimenesions passed in main program
    """drae borders to create zone boundaries"""
    zone_count =3 #3 zones
    sim_width = sim_right - sim_left #calculate width
    zone_width = sim_width // zone_count #calculate zone width

    for i in range(1, zone_count): #draws 2 lines
        x = sim_left + i * zone_width #x co-ord of border
        #draw border
        pg.draw.line(screen, con.BLACK, (x, sim_top), (x, sim_bottom), 2)

    #zone_lefts = [sim_left + i * zone_width for i in range(zone_count)] #create a tuple of zone lefts

def get_zone_lefts():
    """get method to return left of zone"""
    return zone_lefts

def get_zone_width():
    """set method to return width of zone"""
    return zone_width

