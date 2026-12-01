"""Searching algorithms for vehicle records."""
def linear_search(vehicles, field, target):
    """Return the first matching vehicle, or None. O(n) worst/average."""
    target_text = str(target).strip().casefold()
    for vehicle in vehicles:
        if str(getattr(vehicle, field)).strip().casefold() == target_text:
            return vehicle
    return None
