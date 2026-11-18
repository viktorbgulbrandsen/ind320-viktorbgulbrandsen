#weather is moved lag weeks later
def sliding_correlation(weather, reservoir, window=8, lag=0):
    shifted = weather.shift(lag)
    return shifted.rolling(window, center=True).corr(reservoir)
