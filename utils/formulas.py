from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional


@dataclass
class UserInputs:
    sex: str
    age: float
    weight_kg: float
    height_cm: float
    neck_cm: Optional[float] = None
    waist_cm: Optional[float] = None
    hips_cm: Optional[float] = None
    body_fat_pct: Optional[float] = None


ACTIVITY_FACTORS = {
    "Sedentary (little or no exercise)": 1.2,
    "Lightly active (1-3 days/week)": 1.375,
    "Moderately active (3-5 days/week)": 1.55,
    "Very active (6-7 days/week)": 1.725,
    "Extra active (physical job or twice-daily training)": 1.9,
}


def validate_positive(value: float, label: str) -> None:
    if value <= 0:
        raise ValueError(f"{label} must be greater than zero.")


def us_navy_body_fat(sex: str, height_cm: float, neck_cm: float, waist_cm: float, hips_cm: Optional[float] = None) -> float:
    """Returns body fat percentage using the US Navy method.

    Formula expects measurements in cm; converts internally using log10 ratios, so cm is fine
    as long as all circumference measures use the same unit.
    """
    for value, label in [
        (height_cm, "Height"),
        (neck_cm, "Neck"),
        (waist_cm, "Waist"),
    ]:
        validate_positive(value, label)

    sex = sex.lower().strip()
    if sex == "male":
        diff = waist_cm - neck_cm
        if diff <= 0:
            raise ValueError("For the male Navy formula, waist must be greater than neck.")
        return 86.010 * math.log10(diff) - 70.041 * math.log10(height_cm) + 36.76
    if sex == "female":
        if hips_cm is None:
            raise ValueError("Hip measurement is required for the female Navy formula.")
        validate_positive(hips_cm, "Hips")
        diff = waist_cm + hips_cm - neck_cm
        if diff <= 0:
            raise ValueError("For the female Navy formula, waist + hips must be greater than neck.")
        return 163.205 * math.log10(diff) - 97.684 * math.log10(height_cm) - 78.387
    raise ValueError("Sex must be 'male' or 'female'.")


def lean_body_mass(weight_kg: float, body_fat_pct: float) -> float:
    validate_positive(weight_kg, "Weight")
    if not (0 <= body_fat_pct < 100):
        raise ValueError("Body fat percentage must be between 0 and 100.")
    return weight_kg * (1 - body_fat_pct / 100)


def bmr_mifflin_st_jeor(sex: str, weight_kg: float, height_cm: float, age: float) -> float:
    s = 5 if sex.lower().strip() == "male" else -161
    return (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + s


def bmr_harris_benedict_revised(sex: str, weight_kg: float, height_cm: float, age: float) -> float:
    if sex.lower().strip() == "male":
        return 88.362 + (13.397 * weight_kg) + (4.799 * height_cm) - (5.677 * age)
    return 447.593 + (9.247 * weight_kg) + (3.098 * height_cm) - (4.330 * age)


def bmr_original_harris_benedict(sex: str, weight_kg: float, height_cm: float, age: float) -> float:
    if sex.lower().strip() == "male":
        return 66.4730 + (13.7516 * weight_kg) + (5.0033 * height_cm) - (6.7550 * age)
    return 655.0955 + (9.5634 * weight_kg) + (1.8496 * height_cm) - (4.6756 * age)


def bmr_schofield(sex: str, weight_kg: float, age: float) -> float:
    sex = sex.lower().strip()
    if sex == "male":
        if 18 <= age < 30:
            return 15.057 * weight_kg + 692.2
        if 30 <= age < 60:
            return 11.472 * weight_kg + 873.1
        return 11.711 * weight_kg + 587.7
    if 18 <= age < 30:
        return 14.818 * weight_kg + 486.6
    if 30 <= age < 60:
        return 8.126 * weight_kg + 845.6
    return 9.082 * weight_kg + 658.5


def bmr_katch_mcardle(lean_mass_kg: float) -> float:
    validate_positive(lean_mass_kg, "Lean mass")
    return 370 + (21.6 * lean_mass_kg)


def bmr_cunningham(lean_mass_kg: float) -> float:
    validate_positive(lean_mass_kg, "Lean mass")
    return 500 + (22 * lean_mass_kg)


def tdee_from_bmr(bmr: float, activity_factor: float) -> float:
    validate_positive(bmr, "BMR")
    validate_positive(activity_factor, "Activity factor")
    return bmr * activity_factor


def healthy_range_average(values: list[float]) -> float:
    usable = [v for v in values if v is not None]
    if not usable:
        raise ValueError("No values provided for averaging.")
    return sum(usable) / len(usable)
