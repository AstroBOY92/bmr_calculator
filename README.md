# BMR Calculator - dedicated to Desina La Purga-Francesine aka Perillaccio

A simple Streamlit app to estimate:

- body fat percentage
- lean body mass
- BMR using multiple formulas
- TDEE using an activity multiplier

## Included formulas

The app calculates BMR using:

- Mifflin-St Jeor
- Harris-Benedict (revised)
- Harris-Benedict (original)
- Schofield
- Katch-McArdle
- Cunningham

It also supports lean body mass calculation using either:

- direct body-fat % input, or
- US Navy body-fat estimation from body measurements

## Project structure

```text
 desina_bmr_app_rebuilt/
 ├── app.py
 ├── requirements.txt
 ├── README.md
 ├── .streamlit/
 │   └── config.toml
 ├── utils/
 │   └── formulas.py
 └── docs/
     └── BMR_and_Lean_Mass_Guide_EN.docx
```

## How to run locally

```bash
python -m venv .venv
source .venv/bin/activate   # macOS / Linux
# .venv\Scripts\activate    # Windows
pip install -r requirements.txt
streamlit run app.py
```

## Notes

- The app is intended for educational and estimation purposes.
- Results vary depending on the formula used.
- Katch-McArdle and Cunningham are especially useful when body-fat % is known or estimated reasonably well.

## Included Word guide

A Word document is included in the `docs/` folder:

- `docs/BMR_and_Lean_Mass_Guide_EN.docx`

This guide explains the calculations in general English and can be shared separately if needed.
