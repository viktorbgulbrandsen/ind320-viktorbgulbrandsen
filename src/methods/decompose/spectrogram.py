import numpy as np
import pandas as pd
from scipy.signal import stft

from src.methods.decompose.seasonal_trend_decomposition import per_year


#amplitude per frequency in cycles per year and per window
def spectrogram(series, window_length=104, overlap=78):
    values = series.to_numpy(dtype=float)

    #no boundary and no padding so every window lies inside the data
    fs = per_year(series)
    frequency, years, z = stft(values, fs=fs, nperseg=window_length, noverlap=overlap,
                               detrend="constant", boundary=None, padded=False)
    centres = series.index[0] + pd.to_timedelta(years * 365.25, unit="D")
    return frequency, centres, np.abs(z)
