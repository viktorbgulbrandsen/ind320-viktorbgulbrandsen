import math

import pandas as pd
from river import linear_model, optim, preprocessing, time_series


#how close the week is to each month as in the book
def season_features(date):
    day = date.dayofyear
    features = {}
    for month in range(12):
        middle = 15 + 30.4 * month
        distance = min(abs(day - middle), 365 - abs(day - middle)) / 30.4
        features[f"month{month + 1}"] = math.exp(-distance ** 2)
    return features


#fill of the coming weeks from a table of bind
def forecast_fill(table, horizon=12, history=520, p=2, d=1, q=4, m=52, sp=0, sd=0, sq=0):
    table = table.dropna().iloc[-history:]
    fill = table["fill"]
    extra = table.drop(columns="fill")

    scaler = preprocessing.StandardScaler()
    linear = linear_model.LinearRegression(optimizer=optim.SGD(0.001), intercept_lr=0.05)
    model = time_series.SNARIMAX(p=p, d=d, q=q, m=m, sp=sp, sd=sd, sq=sq, regressor=scaler | linear)
    for date, value in fill.items():
        x = extra.loc[date].to_dict()
        x.update(season_features(date))
        model.learn_one(value, x)

    #a week ahead gets the mean of the same week number in the history
    means = extra.groupby(extra.index.isocalendar().week.to_numpy()).mean()
    dates = pd.date_range(fill.index[-1] + pd.Timedelta(days=7), periods=horizon, freq="7D")
    future = []
    for date in dates:
        x = means.loc[date.isocalendar().week].to_dict()
        x.update(season_features(date))
        future.append(x)

    values = model.forecast(horizon=horizon, xs=future)
    return pd.Series(values, index=dates)
