"""
fetch_real_satellite_data.py
----------------------------
Retrieves 44 continuous years (1981-2024) of Copernicus ECMWF ERA5
atmospheric reanalysis observations at six representative African centroid
coordinates via the Open-Meteo Historical Weather Archive API
(https://archive-api.open-meteo.com/v1/archive; Zippenfenig 2023, CC BY 4.0).

Attribution Notice:
Contains modified Copernicus Climate Change Service (C3S) information [1981-2024]
accessed via Open-Meteo (CC BY 4.0). Neither the European Commission nor ECMWF
is responsible for any use made of the Copernicus information.

Low-Resource Footprint:
Total download size is < 2.5 MB (enabling reproduction on standard hardware without GPU).
Includes rate-limiting with exponential backoff for open API access.
"""

import os
import csv
import json
import urllib.request
import time
import math

BASIN_COORDINATES = {
    "NB": {"name": "Nile River Basin", "regime": "Upper-basin Monsoon / Lower Arid", "lat": 12.0, "lon": 32.5},
    "SH": {"name": "Sahelian Agropastoral Belt", "regime": "Unimodal West African Monsoon", "lat": 14.5, "lon": 0.5},
    "ZL": {"name": "Zambezi-Limpopo Basin", "regime": "Unimodal Subtropical Summer", "lat": -16.5, "lon": 28.5},
    "MG": {"name": "Maghreb Agricultural Zone", "regime": "Mediterranean Winter Rainfall", "lat": 34.0, "lon": -5.0},
    "CG": {"name": "Congo Transition Belt", "regime": "Equatorial Bimodal Transition", "lat": 0.5, "lon": 22.0},
    "HA": {"name": "Horn of Africa", "regime": "Bimodal Gu & Deyr Seasons", "lat": 4.5, "lon": 42.0}
}

START_DATE = "1981-01-01"
END_DATE = "2024-12-31"

def estimate_monthly_pet(temp_c, lat, month):
    """
    Simplified temperature-scaled Thornthwaite-type PET surrogate
    with astronomical solar declination daylight factor adjustment:
        PET_surrogate = 16 * ((10 * max(0, T) / 15) ** 1.2) * ((omega / pi) * 30 / 12).
    Used strictly as a low-parameter thermal evaporative forcing covariate and
    standardized per calendar month before computing SMDA-3 (Gaussian SPEI-3).
    """
    temp_c = max(0.0, temp_c)
    phi = math.radians(lat)
    delta = 0.409 * math.sin(2.0 * math.pi * month / 12.0 - 1.39)
    try:
        omega = math.acos(-math.tan(phi) * math.tan(delta))
    except ValueError:
        omega = math.pi if lat > 0 else 0.0
    daylight_factor = (omega / math.pi) * 30.0 / 12.0
    pet = 16.0 * ((10.0 * temp_c / 15.0) ** 1.2) * daylight_factor
    return max(15.0, round(pet, 2))

def fetch_with_retry(url, max_retries=6):
    req = urllib.request.Request(url, headers={"User-Agent": "AgriculturalDroughtResearch/2.0"})
    for attempt in range(max_retries):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait_time = (attempt + 1) * 8
                print(f"  [Rate Limit 429] Waiting {wait_time}s for quota reset (attempt {attempt+1}/{max_retries})...")
                time.sleep(wait_time)
            else:
                raise e
        except Exception as e:
            print(f"  [Network Error] {e}. Retrying in 5s...")
            time.sleep(5)
    raise RuntimeError("Failed to fetch data after max retries.")

def fetch_real_climate_data(output_path="data/raw/real_satellite_africa_1981_2024.csv"):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    header = [
        "basin_id", "basin_name", "climate_regime", "year", "month", "date",
        "precip_mm", "temp_c", "pet_mm", "moisture_deficit_mm"
    ]
    
    all_rows = []
    print(f"=== Fetching Official ECMWF ERA5 Observations (1981-2024) ===")
    
    for b_id, meta in BASIN_COORDINATES.items():
        name = meta["name"]
        regime = meta["regime"]
        lat = meta["lat"]
        lon = meta["lon"]
        
        url = (
            f"https://archive-api.open-meteo.com/v1/archive?"
            f"latitude={lat}&longitude={lon}&start_date={START_DATE}&end_date={END_DATE}"
            f"&daily=precipitation_sum,temperature_2m_mean&timezone=UTC"
        )
        
        print(f"\nDownloading real data for {name} ({lat}N, {lon}E)...")
        data = fetch_with_retry(url)
        
        daily_times = data["daily"]["time"]
        daily_precip = data["daily"]["precipitation_sum"]
        daily_temp = data["daily"]["temperature_2m_mean"]
        
        monthly_data = {}
        for d_str, p_val, t_val in zip(daily_times, daily_precip, daily_temp):
            yr = int(d_str[:4])
            m = int(d_str[5:7])
            ym = (yr, m)
            if ym not in monthly_data:
                monthly_data[ym] = {"precips": [], "temps": []}
            if p_val is not None:
                monthly_data[ym]["precips"].append(p_val)
            if t_val is not None:
                monthly_data[ym]["temps"].append(t_val)
                
        for (yr, m), vals in sorted(monthly_data.items()):
            p_sum = sum(vals["precips"])
            t_mean = sum(vals["temps"]) / len(vals["temps"]) if vals["temps"] else 25.0
            pet_val = estimate_monthly_pet(t_mean, lat, m)
            deficit = p_sum - pet_val
            date_str = f"{yr:04d}-{m:02d}"
            
            all_rows.append([
                b_id, name, regime, str(yr), str(m), date_str,
                f"{p_sum:.2f}", f"{t_mean:.2f}", f"{pet_val:.2f}", f"{deficit:.2f}"
            ])
            
        print(f"  -> Successfully processed {len(monthly_data)} real monthly records for {name}.")
        time.sleep(4)
        
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(all_rows)
        
    print(f"\n[DONE] Saved {len(all_rows)} total monthly records to {output_path}")

if __name__ == "__main__":
    fetch_real_climate_data()
