# Vehicle Inventory Management System

A Python/Tkinter coursework project demonstrating object-oriented programming,
a custom hash table with separate chaining, linear search, merge sort, JSON
persistence, and automated tests.

## Requirements
- Python 3.10 or newer
- Tkinter (normally included with standard Windows Python installations)

## Run
From this folder:
```bash
python main.py
```

The application starts with five sample vehicles and their included local PNG
photos. Add, update, delete, search, sort and save inventory records through
the graphical interface. Use the Save inventory button to persist changes in
`data/vehicles.json`.

## Run tests
```bash
python -m unittest discover -s tests -v
```

## Project structure
- `vehicle.py`: Vehicle data model and validation
- `hash_table.py`: Custom hash table with separate chaining
- `inventory.py`: Inventory operations
- `searching.py`: Linear search
- `sorting.py`: Merge sort
- `storage.py`: JSON file persistence
- `main.py`: Tkinter graphical user interface
- `assets/`: Included vehicle photographs
- `tests/`: Automated unit tests

## Data structure and algorithm notes
- Hash table lookup: O(1) average, O(n) worst case with collisions.
- Hash table insertion: O(1) average, O(n) worst case in a bucket.
- Linear search: O(n) average/worst case.
- Merge sort: O(n log n) time and O(n) auxiliary space.
- Listing all vehicles: O(n).

The hash table uses separate chaining. A Python list of bucket lists stores
colliding key-value pairs. The application creates a list view when it needs
to display or sort all records.
