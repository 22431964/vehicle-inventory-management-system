import tempfile
import unittest
from pathlib import Path
from vehicle import Vehicle
from hash_table import HashTable
from inventory import Inventory
from searching import linear_search
from sorting import merge_sort
from storage import save_vehicles, load_vehicles

def sample(reg="AB12 CDE", price=12000, mileage=30000):
    return Vehicle(reg, "Ford", "Focus", 2021, mileage, price, "Petrol")

class VehicleTests(unittest.TestCase):
    def test_vehicle_normalises_registration_and_make(self):
        v = Vehicle(" ab12 cde ", "ford", "Focus", 2021, 100, 1000, "petrol")
        self.assertEqual(v.registration, "AB12 CDE")
        self.assertEqual(v.make, "Ford")

    def test_rejects_negative_mileage(self):
        with self.assertRaises(ValueError):
            sample(mileage=-1)

    def test_hash_table_insert_get_remove_and_collision(self):
        table = HashTable(capacity=1)
        table.put("a", 1)
        table.put("b", 2)
        self.assertEqual(table.get("a"), 1)
        self.assertEqual(table.get("b"), 2)
        self.assertEqual(table.remove("a"), 1)
        self.assertIsNone(table.get("a"))
        self.assertEqual(len(table), 1)

    def test_hash_table_updates_existing_key(self):
        table = HashTable()
        table.put("x", 1)
        table.put("x", 2)
        self.assertEqual(table.get("x"), 2)
        self.assertEqual(len(table), 1)

    def test_inventory_add_lookup_duplicate_delete(self):
        inventory = Inventory()
        inventory.add(sample())
        self.assertEqual(inventory.get("ab12 cde").make, "Ford")
        with self.assertRaises(ValueError):
            inventory.add(sample())
        self.assertIsNotNone(inventory.delete("AB12 CDE"))
        self.assertEqual(len(inventory), 0)

    def test_update_vehicle(self):
        inventory = Inventory([sample()])
        updated = inventory.update("AB12 CDE", price=15000)
        self.assertEqual(updated.price, 15000)

    def test_linear_search(self):
        vehicles = [sample(), sample("CD34 EFG", 9000)]
        self.assertEqual(linear_search(vehicles, "registration", "CD34 EFG").price, 9000)
        self.assertIsNone(linear_search(vehicles, "registration", "missing"))

    def test_merge_sort(self):
        values = [5, 1, 4, 2, 3]
        self.assertEqual(merge_sort(values, key=lambda x: x), [1, 2, 3, 4, 5])
        self.assertEqual(values, [5, 1, 4, 2, 3])

    def test_inventory_sort_and_filter(self):
        inventory = Inventory([sample("AA11 AAA", 20000), sample("BB22 BBB", 9000)])
        self.assertEqual([v.price for v in inventory.sort("price")], [9000, 20000])
        self.assertEqual(len(inventory.filter(make="Ford", available=True)), 2)

    def test_json_save_and_load(self):
        inventory = [sample()]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "vehicles.json"
            save_vehicles(inventory, path)
            loaded = load_vehicles(path)
            self.assertEqual(loaded[0].registration, "AB12 CDE")

    def test_large_integer_and_large_inventory(self):
        large_number = 2**80
        v = Vehicle("ZZ99 ZZZ", "Test", "Large", 2020, large_number, 2**70, "Electric")
        self.assertEqual(v.mileage, large_number)
        inventory = Inventory()
        for i in range(1000):
            inventory.add(Vehicle(f"REG{i:05}", "Make", "Model", 2020, i, i, "Petrol"))
        self.assertEqual(len(inventory), 1000)
        self.assertIsNotNone(inventory.get("REG00999"))

if __name__ == "__main__":
    unittest.main()
