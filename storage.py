"""JSON persistence for the vehicle inventory."""
import json
from pathlib import Path
from vehicle import Vehicle

def save_vehicles(vehicles, filename):
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump([vehicle.to_dict() for vehicle in vehicles], file, indent=2)

def load_vehicles(filename):
    path = Path(filename)
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as file:
        records = json.load(file)
    if not isinstance(records, list):
        raise ValueError("Inventory file must contain a JSON list.")
    return [Vehicle.from_dict(record) for record in records]
