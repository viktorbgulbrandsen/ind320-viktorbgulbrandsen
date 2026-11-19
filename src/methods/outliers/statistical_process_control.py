import numpy as np
import pandas as pd
from scipy.fft import dct, idct
from scipy.stats import median_abs_deviation

YEAR = pd.Timedelta(days=365.25)


#series without its slow part
#cutoff is in cycles per year
def remove_slow(series, cutoff=12):
    values = series.to_numpy(dtype=float)
    years = (series.index[-1] - series.index[0]) / YEAR
    frequency = np.arange(len(values)) / (2 * years)
    coefficients = dct(values, type=1, norm="forward")
    coefficients[frequency < cutoff] = 0
    return idct(coefficients, type=1, norm="forward")


#median and mad so the outliers do not move the limits
def spc_limits(satv, n_std=3):
    centre = np.median(satv)
    spread = median_abs_deviation(satv, scale="normal")
    return centre - n_std * spread, centre + n_std * spread
