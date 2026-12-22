# Virus Outbreak Simulator

An interactive agent-based simulation of how a virus spreads through a population, and how public health interventions (lockdowns, mask mandates and vaccines) change the outcome under a limited budget. Built in Python with Pygame.

![Simulation running](docs/simulation.png)

## About this project

I built this for my A-Level Computer Science coursework (NEA), where it scored **96%**. It was developed to a fixed deadline alongside my other A-Levels, so I focused my time on what interested me most: modelling how a disease spreads, testing how interventions change the outcome, and analysing the results through statistics, forecasting and reinforcement learning. The interface is functional rather than polished.

The project grew out of my interest in health data science: using data and models to understand how outbreaks behave and to inform public health decisions.

### Project documentation

The [full write-up](docs/documentation.pdf) (501 pages) documents the whole process. The best places to start are:

- **Analysis (p. 7):** the problem, stakeholder interviews, computational methods, research into existing simulators, and success criteria
- **Design (p. 44):** decomposition of the problem, algorithms, class diagrams, database design and test plans
- **Development (p. 148):** the development story across four iterations, with testing at each stage
- **Testing and evaluation (pp. 314 and 357):** post-development and usability testing with stakeholders, evaluation against the success criteria, limitations and next steps

The code listing in the write-up is the version I submitted. This repository includes later bug fixes.

## Features

**Agent-based model.** Each person is an agent that moves around the simulation area and is either susceptible, infected, immune or dead. Infection spreads through contact, with each agent's chance of catching the virus, dying, recovering and losing immunity driven by the virus parameters.

**Custom or historic viruses.** Design your own virus with sliders (population, initial infections, infection rate, death rate, infection and immunity periods, compliance rate, budget), or run presets for COVID-19, Ebola and HIV stored in the database.

**Interventions with costs and trade-offs.** Every intervention draws from a fixed budget:
- *Lockdown* confines compliant agents to one of three zones, limiting mixing between them.
- *Mask mandates* halve the infection probability for compliant agents, for a set duration with a cooldown before the next one.
- *Vaccines* come in two types: a quick, cheap, less effective option, and a slower, more expensive, more effective one, each with a production delay before it takes effect.

**Results dashboard.** After a run, the dashboard shows infection, death and recovery curves (with the intervention marked), summary statistics such as peak infections and growth rates, and lets you export the graphs as a PDF.

**Forecasting.** An AR(1) time-series model, implemented from scratch, forecasts the number of infections a chosen number of days ahead.

**Reinforcement learning.** A tabular Q-learning agent trains on a simulation's results to learn when a lockdown is worth imposing. It describes each day by infection level, growth trend and days since the last lockdown, then displays the learned policy on the dashboard.

**Persistent storage.** Simulations, daily results, interventions and learned policies are saved in a SQLite database, so a saved simulation can be reloaded by name.

![Results dashboard](docs/dashboard.png)

## Getting started

You'll need Python 3.10 or newer.

```bash
git clone https://github.com/tiamarosek/virus-outbreak-simulator.git
cd virus-outbreak-simulator
pip install -r requirements.txt
python main.py
```

Click the launch button, then choose **Custom Virus** to design your own virus, **Historic Virus** to run a preset, or **Load Simulation** to reload one you've saved. On the simulation screen, press play to start, tick the boxes on the right to apply interventions, then pause and press **Next** to see the dashboard.

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Entry point: screens, UI components and the main game loop |
| `agents.py` | The agent class: movement, infection, recovery and immunity |
| `zones.py` | Splits the simulation area into zones for lockdowns |
| `database.py` | All SQLite reads and writes |
| `graphs.py` | Matplotlib graphs, rendered into Pygame and exported to PDF |
| `summary_stats.py` | Statistics shown on the dashboard |
| `forecast.py` | AR(1) infection forecast |
| `reinforcement_learning.py` | Q-learning agent for lockdown policy |
| `textbox.py` | Text input component |
| `constants.py` | Screen size, colours, fonts and costs |
| `VirusSimulatorDB.db` | Database containing the historic virus presets |

## Built with

Python, Pygame, SQLite, Matplotlib and NumPy.
