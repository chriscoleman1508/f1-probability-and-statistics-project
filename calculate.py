
import pandas as pd

races = pd.read_csv("data/races.csv")
results = pd.read_csv("data/results.csv", na_values=["\\N"])
pits = pd.read_csv("data/pit_stops.csv")
statuses = pd.read_csv("data/status.csv")

races = races[races["year"] == 2024]
data = results.merge(races[["raceId", "name"]], on="raceId")
data = data.merge(statuses[["statusId", "status"]], on="statusId", how="left")
pit_counts = pits.groupby(["raceId", "driverId"]).size().reset_index(name="Pit Stops")

data = data.merge(pit_counts, on=["raceId", "driverId"], how="left")
data["Pit Stops"] = data["Pit Stops"].fillna(0).astype(int)
data["grid"] = pd.to_numeric(data["grid"], errors="coerce")
data["position"] = pd.to_numeric(data["position"], errors="coerce")

def finished_race(status):
    if status == "Finished":
        return True

    if not isinstance(status, str):
        return False

    if status.startswith("+") and (status.endswith(" Lap") or status.endswith(" Laps")):
        number = status.split(" ")[0][1:]
        return number.isdigit() and len(number) > 0

    return False

data = data[
    data["status"].apply(finished_race)
    & (data["grid"] > 0)
    & (data["position"] > 0)
].copy()

data["Positions Gained"] = data["grid"] - data["position"]

final = data[["Pit Stops", "grid", "Positions Gained"]].copy()
final = final.rename(columns={"grid": "Starting Position"})
final.insert(0, "Observation", range(1, len(final) + 1))
final.to_csv("f1_project.csv", index=False)

print(final.head(10))
print("Total observations:", len(final))
print("Saved f1_project.csv")