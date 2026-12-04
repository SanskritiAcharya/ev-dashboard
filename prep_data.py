# One-off script that turns the raw Kaggle CSV into the smaller file the dashboard reads.
import pandas as pd
import pycountry_convert as pc

raw = pd.read_csv("raw/global_power_plant_database.csv", low_memory=False)

family_of = {
    "Coal": "Fossil", "Gas": "Fossil", "Oil": "Fossil", "Petcoke": "Fossil", "Cogeneration": "Fossil",
    "Nuclear": "Nuclear",
    "Hydro": "Renewable", "Solar": "Renewable", "Wind": "Renewable", "Biomass": "Renewable",
    "Geothermal": "Renewable", "Wave and Tidal": "Renewable",
    "Waste": "Other", "Storage": "Other", "Other": "Other",
}
continent_names = {"AF": "Africa", "AS": "Asia", "EU": "Europe", "NA": "North America",
                   "SA": "South America", "OC": "Oceania", "AN": "Antarctica"}
# codes pycountry_convert doesn't know
manual = {"XKX": "Europe", "TLS": "Asia", "ESH": "Africa", "ATA": "Antarctica"}


def continent(code):
    if code in manual:
        return manual[code]
    try:
        return continent_names[pc.country_alpha2_to_continent_code(pc.country_alpha3_to_country_alpha2(code))]
    except KeyError:
        return "Other"


gen_cols = [c for c in raw.columns if c.startswith("generation_gwh_")]
plants = pd.DataFrame({
    "country": raw["country"],
    "country_name": raw["country_long"],
    "continent": raw["country"].map(continent),
    "plant_name": raw["name"],
    "capacity_mw": raw["capacity_mw"],
    "lat": raw["latitude"].round(4),
    "lon": raw["longitude"].round(4),
    "fuel": raw["primary_fuel"],
    "family": raw["primary_fuel"].map(family_of),
    # fractional years are capacity-weighted averages of units built in different years
    "commissioning_year": raw["commissioning_year"].round(),
    "has_reported_gen": raw[gen_cols].notna().any(axis=1),
    "reported_gen_2017_gwh": raw["generation_gwh_2017"].round(1),
    "estimated_gen_gwh": raw["estimated_generation_gwh"].round(1),
})
print(plants["continent"].value_counts(dropna=False))
plants.to_csv("data/power_plants.csv", index=False)
print(plants.shape)
