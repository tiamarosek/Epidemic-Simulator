
def ar1_prediction(infected, horizon, population_size):
    """Simple AR(1) model to forecast infections"""

    # no data yet (e.g. simulation hasn't run), so nothing to forecast
    if len(infected) == 0:
        return 0

    # initialise variables used to estimate the AR(1) coefficient (phi)
    numerator = 0
    denominator = 0

    # iterate through infection data starting from the second value
    for t in range(1, len(infected)):
        # calculate numerator for phi estimation
        numerator += infected[t] * infected[t-1]
        # calculate denominator for phi estimation
        denominator += infected[t-1] ** 2

    # compute coefficient (phi)
    if denominator == 0:
        return round(infected[-1])
    phi = numerator / denominator

    # use last infection value as starting point
    prediction = infected[-1]

    # forecast forward
    for _ in range(horizon):
        # each future value depends on the previous predicted value
        prediction = phi * prediction

    # ensure prediction cannot exceed population size
    prediction = min(prediction, population_size)

    #return to program
    return round(prediction)
