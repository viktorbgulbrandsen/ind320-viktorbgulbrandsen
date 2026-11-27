import pandas as pd
from statsmodels.tsa.seasonal import STL

YEAR = pd.Timedelta(days=365.25)


#rows in one year
def per_year(series):
    step = series.index[1] - series.index[0]
    return YEAR / step


#one season is one year
def stl_parts(series, seasonal=13, trend=105, robust=False):
    period = round(per_year(series))
    stl = STL(series, period=period, seasonal=seasonal, trend=trend, robust=robust)
    fit = stl.fit()
    return fit.trend, fit.seasonal, fit.resid
