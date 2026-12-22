import constants as con
from database import get_intervention_start

peak_value = None
peak_time = None
def display_stats(simulation_id,timesteps, infected, dead, recovered,screen ):
    """display summary statistics """
    global peak_value, peak_time
    # nothing to summarise yet (e.g. simulation not run)
    if len(infected) == 0:
        text_surface = con.FONT_SMALL.render("No results to summarise yet", True, con.WHITE)
        screen.blit(text_surface, (27, 110))
        return
    #peak infected: highest number infected and the day it happened
    peak_value = max(infected)
    peak_time = timesteps[infected.index(peak_value)]

    growth_rates = []
    #Infection growth rate
    for i in range(1, len(infected)):
        if infected[i - 1] > 0:
            growth = (infected[i] - infected[i - 1]) / infected[i - 1]
            growth_rates.append(growth)
   # print("growth rates:", growth_rates)
    if len(growth_rates) == 0: #no infections to grow from
        growth_rates = [0]
    max_growth = max(growth_rates)
   # print("Max growth rate:", max_growth)

    #death rate
    #print(dead[-1], (len(timesteps)//10))
    #print("observed death rate:", (dead[-1]) / (len(timesteps)//10))
    intervention = get_intervention_start(simulation_id)
    if intervention: #compare growth before and after the intervention ended
        intervention_end = intervention[2]
        before = growth_rates[:intervention_end]
        after = growth_rates[intervention_end:]
    else: #no interventions used
        before = growth_rates
        after = []

    avg_before = sum(before) / len(before) if len(before) > 0 else 0
    if len(after) > 0:
        avg_after = sum(after) / len(after)
    else:
        avg_after = sum(after)

    stats = [
        f"Peak infected: {int(peak_value)}",
        f"Peak day: {int(peak_time)}",
        f"Total deaths: {int(dead[-1])}",
        f"observed death rate:{((dead[-1]) / (len(timesteps)/10)):.2f}",
        f"Total immune: {int(recovered[-1])}",
        f"Avg growth rate: {(sum(growth_rates) / len(growth_rates)):.2f}",
        f"Max growth rate: {max_growth:.2f}",
        f"Intervention effectiveness:{(avg_before - avg_after):.2f}%",
    ]

    y = 110
    for stat in stats:
        text_surface = con.FONT_SMALL.render(stat, True, con.WHITE)
        screen.blit(text_surface, (27, y))
        y += 30

