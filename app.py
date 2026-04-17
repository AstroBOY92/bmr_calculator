from __future__ import annotations

import streamlit as st
import pandas as pd

from utils.formulas import (
    ACTIVITY_FACTORS,
    bmr_cunningham,
    bmr_harris_benedict_revised,
    bmr_katch_mcardle,
    bmr_mifflin_st_jeor,
    bmr_original_harris_benedict,
    bmr_schofield,
    healthy_range_average,
    lean_body_mass,
    tdee_from_bmr,
    us_navy_body_fat,
)

st.set_page_config(
    page_title="BMR Calculator - dedicated to Desina La Purga-Francesine aka Perillaccio",
    page_icon="🔥",
    layout="wide",
)

st.title("BMR Calculator - dedicated to Desina La Purga-Francesine aka Perillaccio")
st.caption("Estimate body fat, lean body mass, BMR across multiple formulas, and daily energy needs.")

with st.sidebar:
    st.header("How this app works")
    st.markdown(
        """
        1. Enter sex, age, weight, and height.  
        2. Either enter body-fat % directly or estimate it from body measurements.  
        3. Review BMR across several formulas.  
        4. Optionally estimate TDEE using an activity factor.
        """
    )
    st.info("The formulas are estimates, not a medical diagnosis.")

col1, col2 = st.columns([1.1, 1])

with col1:
    st.subheader("Inputs")
    sex = st.selectbox("Sex", ["female", "male"], index=0)
    age = st.number_input("Age (years)", min_value=1.0, max_value=120.0, value=42.0, step=1.0)
    weight_kg = st.number_input("Weight (kg)", min_value=1.0, max_value=500.0, value=65.0, step=0.1)
    height_cm = st.number_input("Height (cm)", min_value=50.0, max_value=260.0, value=165.0, step=0.1)

    st.markdown("### Body composition input mode")
    mode = st.radio(
        "Choose how to provide body composition",
        ["Enter body-fat % directly", "Estimate body-fat % from measurements (US Navy)"],
        horizontal=False,
    )

    body_fat_pct = None
    navy_error = None

    if mode == "Enter body-fat % directly":
        body_fat_pct = st.number_input(
            "Body fat (%)",
            min_value=0.0,
            max_value=80.0,
            value=30.0 if sex == "female" else 20.0,
            step=0.1,
        )
    else:
        neck_cm = st.number_input("Neck circumference (cm)", min_value=1.0, max_value=100.0, value=32.0, step=0.1)
        waist_cm = st.number_input("Waist circumference (cm)", min_value=1.0, max_value=250.0, value=78.0, step=0.1)
        hips_cm = None
        if sex == "female":
            hips_cm = st.number_input("Hip circumference (cm)", min_value=1.0, max_value=250.0, value=98.0, step=0.1)
        try:
            body_fat_pct = us_navy_body_fat(sex, height_cm, neck_cm, waist_cm, hips_cm)
        except Exception as exc:
            navy_error = str(exc)

    st.markdown("### Activity")
    activity_label = st.selectbox("Activity level", list(ACTIVITY_FACTORS.keys()), index=2)
    activity_factor = ACTIVITY_FACTORS[activity_label]

compute = st.button("Calculate", type="primary", use_container_width=True)

if compute:
    if navy_error:
        st.error(navy_error)
    else:
        lbm = lean_body_mass(weight_kg, body_fat_pct)

        bmrs = {
            "Mifflin-St Jeor": bmr_mifflin_st_jeor(sex, weight_kg, height_cm, age),
            "Harris-Benedict (revised)": bmr_harris_benedict_revised(sex, weight_kg, height_cm, age),
            "Harris-Benedict (original)": bmr_original_harris_benedict(sex, weight_kg, height_cm, age),
            "Schofield": bmr_schofield(sex, weight_kg, age),
            "Katch-McArdle": bmr_katch_mcardle(lbm),
            "Cunningham": bmr_cunningham(lbm),
        }

        avg_bmr = healthy_range_average(list(bmrs.values()))
        tdee_values = {name: tdee_from_bmr(value, activity_factor) for name, value in bmrs.items()}
        avg_tdee = healthy_range_average(list(tdee_values.values()))

        with col2:
            st.subheader("Key outputs")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Body fat %", f"{body_fat_pct:.1f}%")
            m2.metric("Lean body mass", f"{lbm:.1f} kg")
            m3.metric("Average BMR", f"{avg_bmr:.0f} kcal/day")
            m4.metric("Average TDEE", f"{avg_tdee:.0f} kcal/day")

        st.markdown("---")
        st.subheader("BMR by formula")
        bmr_df = pd.DataFrame(
            {
                "Formula": list(bmrs.keys()),
                "BMR (kcal/day)": [round(v, 1) for v in bmrs.values()],
                "Estimated TDEE (kcal/day)": [round(tdee_values[k], 1) for k in bmrs.keys()],
            }
        )
        st.dataframe(bmr_df, use_container_width=True, hide_index=True)

        st.subheader("Interpretation")
        st.markdown(
            f"""
            - **Body fat % used:** {body_fat_pct:.1f}%  
            - **Lean body mass:** {lbm:.1f} kg  
            - **Activity factor applied:** {activity_factor} ({activity_label})  
            - **Practical midpoint BMR:** {avg_bmr:.0f} kcal/day  
            - **Practical midpoint TDEE:** {avg_tdee:.0f} kcal/day
            """
        )

        with st.expander("Show formulas used"):
            st.markdown(
                """
                **Mifflin-St Jeor**  
                Male: `10×weight + 6.25×height - 5×age + 5`  
                Female: `10×weight + 6.25×height - 5×age - 161`

                **Harris-Benedict (revised)**  
                Male: `88.362 + 13.397×weight + 4.799×height - 5.677×age`  
                Female: `447.593 + 9.247×weight + 3.098×height - 4.330×age`

                **Harris-Benedict (original)**  
                Male: `66.4730 + 13.7516×weight + 5.0033×height - 6.7550×age`  
                Female: `655.0955 + 9.5634×weight + 1.8496×height - 4.6756×age`

                **Schofield**  
                Age-banded and weight-based.

                **Katch-McArdle**  
                `370 + 21.6×lean body mass`

                **Cunningham**  
                `500 + 22×lean body mass`

                **Lean body mass**  
                `weight × (1 - body fat %)`

                **US Navy body fat estimate**  
                Uses log-based circumference equations from height, neck, waist, and hips (for women).
                """
            )

        csv = bmr_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download results as CSV",
            data=csv,
            file_name="bmr_results.csv",
            mime="text/csv",
        )
else:
    st.markdown("### Ready when you are")
    st.write("Enter the values on the left and click **Calculate**.")

st.markdown("---")
st.caption("Built in Streamlit. Includes multiple BMR formulas and lean-mass estimation.")
