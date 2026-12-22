import random
import constants as con
from database import get_simulation_results,get_intervention_start, get_lockdown_actions

# results = get_simulation_results(36)
# infected = [r[1] for r in results]
# #interventions = get_intervention_start(38)
# lockdowns = get_lockdown_actions(36, len(infected))
# print(infected)
# print(lockdowns)
# print(len(infected))
# print(len(lockdowns))

def init_q_table():
    """initialise q table"""

    #empty q table
    Q = {}

    for infection in range(3):      # low, medium, high
        for growth in range(3):     # decreasing, stable, increasing
            for days in range(6):   # days since lockdown (0–5+)

                Q[(infection, growth, days)] = [0, 0]
                # action 0 = no intervention
                # action 1 = lockdown

    return Q

def get_infection_state(infected, population):
    """discretise infection levels"""
    ratio = infected / max(population,1) # ensures no 0 error

    if ratio < 0.1:
        return 0      # low
    elif ratio < 0.3:
        return 1      # medium
    else:
        return 2      # high

def get_growth_state(growth):
    """discretise growth levels"""
    if growth < -0.05:
        return 0      # decreasing
    elif growth < 0.05:
        return 1      # stable
    else:
        return 2      # increasing

def get_state(infected, population, growth, timestep,lockdown_end_day):
    """turn raw result data into states for agent"""
    infection_state = get_infection_state(infected, population)
    growth_state = get_growth_state(growth)

    days_since_lockdown = timestep - lockdown_end_day
    days_state = min(days_since_lockdown, 5)

    return (infection_state, growth_state, days_state)


def choose_action(Q, state, epsilon):
    """use epsilon greedy to derive best action
    explores or exploits based on random
    """
    if random.random() < epsilon:
        return random.choice([0,1]) #explore options (don't pick yet)

    return Q[state].index(max(Q[state])) #exploit options (pick w/ highest reward)

def calculate_reward(infected, intervention_cost):
    """reward function. aim to minimise infections levels and cost"""
    #weight infection and cost differently
    infection_penalty = infected * -1 #Lower infections = higher reward.
    cost_penalty = intervention_cost * -0.1

    reward = infection_penalty + cost_penalty

    return reward

# core eqn: Q(s,a) ← Q(s,a) + α [ R + γ max Q(s',a') − Q(s,a) ]

def update_q(Q, state, action, reward, next_state, alpha, gamma):
    """update q table
    alpha = learning rate
    gamma = discount factor
    """
    best_future = max(Q[next_state])

    Q[state][action] = Q[state][action] + alpha * (
        reward + gamma * best_future - Q[state][action]
    )



def train_from_results(Q, infected_data, actions, population):

    lockdown_end_day = 0

    for i in range(1, len(infected_data)-1):

        infected = infected_data[i]

        growth = infected_data[i] - infected_data[i-1]

        state = get_state(infected, population, growth, i, lockdown_end_day)

        action = actions[i]
        if action ==1:
            cost = con.BASE_LOCKDOWN_COST
        else:
            cost = 0
        reward = calculate_reward(infected, cost)  # lower infections = better

        Q[state][action] += 0.1 * reward

        # update lockdown tracking
        if action == 1:  # lockdown triggered
            lockdown_end_day = i





def derive_policy(Q):
    """optimal policy"""
    policy = {} #empty policy table
    #iterate through states and derive policy
    for state in Q:

        policy[state] = Q[state].index(max(Q[state]))

    return policy


#population = 106
#
# infected_data = [
# 5, 8, 12, 18, 30, 50, 80, 120, 180, 240,
# 300, 350, 380, 360, 330, 290, 240, 200,
# 150, 110, 80, 60, 40, 25, 15
# ]
# print(len(infected_data))
# actions = [
# 0,0,0,0,0,0,0,0,
# 1,1,1,1,
# 0,0,0,0,0,0,
# 0,0,0,0,0,0,0
# ]
# print(len(actions))
Q = init_q_table()
# #
# for _ in range(10000):
#     train_from_results(Q, infected, lockdowns, population)
#
# policy = derive_policy(Q)
#
# print("Learned policy:\n")
#
# for state in policy:
#     if policy[state] == 1:
#         print(state, "->", policy[state])


import pygame as pg

def render_policy_surface(policy, screen, start_pos=(927, 280), line_height=25):
    """Convert Q-learning into a Pygame surface."""

    #labels for each state
    infection_labels = ["Low", "Medium", "High"]
    growth_labels = ["Decreasing", "Stable", "Increasing"]
    days_labels = ["0", "1", "2", "3", "4", "5+"]
    #action descriptions
    action_labels = {0: "No intervention", 1: "Lockdown"}

    x, y = start_pos #where to draw policies on screen
    font = con.FONT_SMALL #font to use
    # Draw header line
    header = f"{'Infection':<10} {'Growth':<10} {'Days':<5} Action"
    screen.blit(font.render(header, True, con.WHITE), (x, y))
    y += line_height
    screen.blit(font.render("-" * 40, True, con.WHITE), (x, y))
    y += line_height

    #  Filter the output to only show states where the action is lockdown
    lockdown_states = [(state, action) for state, action in sorted(policy.items()) if action == 1]
    #Draw each lockdown state in red
    for state, action in lockdown_states:
        infection_state, growth_state, days_state = state
        infection_str = infection_labels[infection_state]
        growth_str = growth_labels[growth_state]
        days_str = days_labels[days_state]
        action_str = action_labels[action]

        # Format the line and align columns
        line = f"{infection_str:<10} {growth_str:<10} {days_str:<5} {action_str}"
        screen.blit(font.render(line, True, (255, 0, 0)), (x, y))  # red for lockdown
        y += line_height

Q = init_q_table()


