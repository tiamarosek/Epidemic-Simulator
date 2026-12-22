import matplotlib.pyplot as plt
import numpy as np
from database import get_simulation_results, get_intervention_start
from matplotlib.backends.backend_agg import FigureCanvasAgg
import pygame as pg


def plot_infection_over_time(simulation_id):
    """plot infection data"""

    simulation_results = get_simulation_results(simulation_id) #return tuple of results
    # access data using indexes
    timesteps = [row[0] for row in simulation_results]
    infected = [row[1] for row in simulation_results]
    deaths = [row[2] for row in simulation_results]
    recovered = [row[3] for row in simulation_results]
    #access matplotlib
    import matplotlib.pyplot as plt

    #plot each line against timestep
    plt.plot(timesteps, infected, label="Infected")
    plt.plot(timesteps, deaths, label="Deaths")
    plt.plot(timesteps, recovered, label="Recovered")

    #label graph and axis
    plt.xlabel("Timestep")
    plt.ylabel("Number of Agents")
    plt.title("Virus Simulation Results")

    #show key
    plt.legend()
    plt.grid()

    #show graph
    plt.show()

#plot_infection_over_time(33)

def create_graph_surface(simulation_id,timesteps, infected, dead, recovered, displaying):
    """turn graph into pygame surface"""

    #create graph container (img and axes)
    fig, ax = plt.subplots(figsize=(5.5,3.7), dpi=100)  # fixed dpi so size matches on every screen
    # label axis
    ax.set_xlabel("Day")
    ax.set_ylabel("Population")

    if displaying == 'infected':
        #plot data
        ax.plot(timesteps, infected, label="Infected")
        # title
        ax.set_title("Infection Curve")
    elif displaying == 'deaths':
        # plot data
        ax.plot(timesteps, dead, label="Dead")
        # title
        ax.set_title("Death Curve")
    elif displaying == 'all':

        # plot each line against timestep
        plt.plot(timesteps, infected, label="Infected")
        plt.plot(timesteps, dead, label="Deaths")
        plt.plot(timesteps, recovered, label="Recovered")

        # label graph and axis
        plt.xlabel("Timestep")
        plt.ylabel("Number of Agents")
        plt.title("Virus Simulation Results")

        # title
        ax.set_title("Virus Simulation Results")

    intervention = get_intervention_start(simulation_id)
    intervention_time = intervention[1] if intervention else None #no interventions used

    if intervention_time and len(infected) > 0:
        ax.axvline(intervention_time, linestyle="--", label="Intervention Start")

        ax.annotate(
            "Intervention begins",
            (intervention_time, max(infected) * 0.8),
            xytext=(intervention_time + 10, max(infected) * 0.9),
            arrowprops=dict(arrowstyle="->")
        )

    #plot key
    ax.legend()
    #add gridlines
    ax.grid()
    #render graph onto canvas background to be exported
    canvas = FigureCanvasAgg(fig)
    canvas.draw()
    renderer = canvas.get_renderer()
    #graph pixel data
    raw_data = renderer.buffer_rgba()
    #Pygame needs to know how big the image is.
    size = canvas.get_width_height()
    #Convert to a Pygame surface
    surface = pg.image.frombuffer(raw_data, size, "RGBA")
    #Closing it frees memory.
    plt.close(fig)
    #Return the surface
    return surface


def save_simulation_graph_pdf(simulation_id, filename="simulation_graph.pdf"):
    """Save simulation graph (infected, deaths, recovered) as a PDF."""
    # Fetch simulation results from db
    simulation_results = get_simulation_results(simulation_id)
    timesteps = [row[0] for row in simulation_results]
    infected = [row[1] for row in simulation_results]
    deaths = [row[2] for row in simulation_results]
    recovered = [row[3] for row in simulation_results]

    # Create figure and axes
    fig, ax = plt.subplots(figsize=(8, 5))

    # Plot all lines
    ax.plot(timesteps, infected, label="Infected", color="orange")
    ax.plot(timesteps, deaths, label="Deaths", color="red")
    ax.plot(timesteps, recovered, label="Recovered", color="green")

    # Label axes and title
    ax.set_xlabel("Timestep")
    ax.set_ylabel("Number of Agents")
    ax.set_title(f"Simulation {simulation_id} Results")
    # Add grid
    ax.grid(True)
    # Add key
    ax.legend()
    # Save to PDF
    fig.savefig(filename, format="pdf", bbox_inches="tight")
    plt.close(fig) #close figure
    print(f"Graph saved as {filename}")


def save_graph_pdf(simulation_id, timesteps, infected, dead, recovered):
    """Save simulation graph as PDF"""
    #create figure and axis
    fig, ax = plt.subplots(figsize=(5.5,3.7))
    #plot lines
    ax.plot(timesteps, infected, label="Infected")
    ax.plot(timesteps, dead, label="Deaths")
    ax.plot(timesteps, recovered, label="Recovered")
    #label axis, add title
    ax.set_xlabel("Day")
    ax.set_ylabel("Population")
    ax.set_title("Virus Simulation Results")
    #draw key
    ax.legend()
    ax.grid() #draw grid
    #save figure as PDF
    fig.savefig(f"simulation_{simulation_id}.pdf")
    #close figure
    plt.close(fig)