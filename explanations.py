def explain(row):
    """Return (what happened, what to check) for one alert row."""
    pct = (row.energy_kwh / row.expected_kwh - 1) * 100
    what = (f"**Biggest alert, {row.timestamp:%d %b, %H:%M}:** used {row.energy_kwh:.0f} kWh, "
            f"normal is {row.expected_kwh:.0f} kWh ({pct:.0f}% higher).")
    if row.timestamp.hour < 6 or row.timestamp.hour >= 20:
        check = "Classroom ACs, lab equipment, lights or water pumps left on after hours."
    elif row.timestamp.dayofweek >= 5:
        check = "Weekend classes or events, and rooms left switched on."
    else:
        check = "Class occupancy, AC settings and heavy lab equipment."
    return what, check
