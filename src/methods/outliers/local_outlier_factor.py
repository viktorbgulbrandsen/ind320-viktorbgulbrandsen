import numpy as np
import pandas as pd
from sklearn.neighbors import LocalOutlierFactor


#contamination is the share that gets marked
def lof_anomalies(series, contamination=0.01):
    values = series.to_numpy(dtype=float)

    #time as second feature so a value is compared with the hours around it
    z = (values - values.mean()) / values.std()
    hours = (series.index - series.index[0]) / pd.Timedelta(hours=1)
    features = np.column_stack([z, 0.01 * hours])

    lof = LocalOutlierFactor(n_neighbors=20, contamination=contamination)
    flagged = lof.fit_predict(features) == -1
    scores = -lof.negative_outlier_factor_
    return flagged, scores
