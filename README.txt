# NYC MTA Ridership Analytics — Streamlit Starter

## Where to put these files
Copy `app.py` and `requirements.txt` into your existing project root:

`/Users/divyanshsharma/Bus-Route-Rationalization-Project-under-DTCA`

The app expects these existing project files:
- `fvdm-uavx.csv` in the project root
- `random_forest_model.pkl` either in the project root or `NYC_MTA_Project_Outputs/`
- Existing analysis CSVs in `NYC_MTA_Project_Outputs/`

The app searches for the model in both locations automatically.

## Mac setup
Open Terminal and run:

```bash
cd "/Users/divyanshsharma/Bus-Route-Rationalization-Project-under-DTCA"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Streamlit should open the app in your browser. If it does not, open:
`http://localhost:8501`

## Stop the app
Return to Terminal and press `Control + C`.

## Important
- Keep the model pickle and CSV outputs in the locations above.
- Run the app from the project root or use the `cd` command above.
- Predictions are estimates from the saved model, not live MTA readings or bus occupancy.
- If your model was trained with a different scikit-learn version, pickle compatibility may require installing the same version used during training.
