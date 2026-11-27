# IND320 dashboard

Live app: https://ind320-viktorbgulbrandsen.streamlit.app/

Project work for IND320 Data to Decision at NMBU.

The work comes in four parts that build on each other. From part 4 on the code is in one folder, 'src/', ordered more strictly by what it does and not which part it came from.

## File tree

```
src/
    data/            fetches from the NVE, Norges Bank, ENTSO-E and open-meteo APIs,
                     reads from MongoDB, and parses every source into one shared field
        apis/        one file per API
        db/          MongoDB
        parsing/     one parser per source
        bindings.py  the shared field, an area and a week
        bind.py      the sources side by side in one table
    methods/         outliers, decomposition and regression
    app/             the pages and what they share
        pages/       one file per page
notebooks/           one notebook per part
streamlit_app.py     the menu of the app
```

## Pages

- Home
- Explore: Latest week, Reservoir data, Cross-border electricity flows, Area map
- Outliers: Time series decomposition, Weather outliers
- Predict: Weather and fill level, Fill level forecast

## Set up

This project uses [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

This installs what the app needs, among them streamlit, pandas, plotly, pymongo, scipy, statsmodels, scikit-learn and river, and Jupyter for the notebooks. Python 3.12.

## Serve the app

```bash
uv run streamlit run streamlit_app.py
```

The live app at streamlit.app runs the same 'streamlit_app.py' at the root.
