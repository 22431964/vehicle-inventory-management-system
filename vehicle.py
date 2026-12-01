"""Vehicle model used by the inventory application."""
from dataclasses import dataclass, asdict

@dataclass
class Vehicle:
    registration: str
    make: str
    model: str
    year: int
    mileage: int
    price: float
    fuel_type: str
    available: bool = True
    image: str = "default.png"

    def __post_init__(self):
        self.registration = self.registration.strip().upper()
        self.make = self.make.strip().title()
        self.model = self.model.strip()
        self.fuel_type = self.fuel_type.strip().title()
        if not self.registration or not self.make or not self.model:
            raise ValueError("Registration, make and model are required.")
        if not 1886 <= int(self.year) <= 2100:
            raise ValueError("Year must be between 1886 and 2100.")
        if int(self.mileage) < 0:
            raise ValueError("Mileage cannot be negative.")
        if float(self.price) < 0:
            raise ValueError("Price cannot be negative.")
        self.year = int(self.year)
        self.mileage = int(self.mileage)
        self.price = float(self.price)
        self.available = bool(self.available)

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**data)
