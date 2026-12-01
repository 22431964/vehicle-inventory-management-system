"""Inventory operations combining a custom hash table and list views."""
from hash_table import HashTable
from searching import linear_search
from sorting import merge_sort

class Inventory:
    def __init__(self, vehicles=None):
        self._by_registration = HashTable()
        for vehicle in vehicles or []:
            self.add(vehicle)

    def add(self, vehicle):
        if self._by_registration.get(vehicle.registration) is not None:
            raise ValueError(f"Registration {vehicle.registration} already exists.")
        self._by_registration.put(vehicle.registration, vehicle)

    def get(self, registration):
        return self._by_registration.get(registration)

    def update(self, registration, **changes):
        current = self.get(registration)
        if current is None:
            return None
        data = current.to_dict()
        data.update(changes)
        updated = type(current).from_dict(data)
        if updated.registration != current.registration:
            if self.get(updated.registration) is not None:
                raise ValueError(f"Registration {updated.registration} already exists.")
            self._by_registration.remove(current.registration)
        self._by_registration.put(updated.registration, updated)
        return updated

    def delete(self, registration):
        return self._by_registration.remove(registration)

    def all_vehicles(self):
        return self._by_registration.values()

    def search(self, field, target):
        return linear_search(self.all_vehicles(), field, target)

    def sort(self, field="price", descending=False):
        if field not in {"price", "mileage", "year", "make", "model"}:
            raise ValueError("Unsupported sort field.")
        result = merge_sort(self.all_vehicles(), key=lambda vehicle: getattr(vehicle, field))
        return list(reversed(result)) if descending else result

    def filter(self, make=None, fuel_type=None, available=None):
        result = self.all_vehicles()
        if make:
            result = [v for v in result if v.make.casefold() == make.casefold()]
        if fuel_type:
            result = [v for v in result if v.fuel_type.casefold() == fuel_type.casefold()]
        if available is not None:
            result = [v for v in result if v.available is available]
        return result

    def __len__(self):
        return len(self._by_registration)
