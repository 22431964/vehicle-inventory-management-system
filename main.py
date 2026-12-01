"""Tkinter graphical interface for the Vehicle Inventory Management System."""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pathlib import Path

from vehicle import Vehicle
from inventory import Inventory
from storage import save_vehicles, load_vehicles

BASE_DIR = Path(__file__).resolve().parent
ASSET_DIR = BASE_DIR / "assets"
DATA_FILE = BASE_DIR / "data" / "vehicles.json"

SAMPLE_VEHICLES = [
    Vehicle("KD15 NYM", "BMW", "330i", 2022, 25000, 32000, "Petrol", True, "bmw.png"),
    Vehicle("V100 AFG", "Ford", "Fiesta", 2021, 35000, 14000, "Petrol", True, "ford.png"),
    Vehicle("AJ23 GAP", "Audi", "A4", 2023, 18000, 28000, "Diesel", True, "audi.png"),
    Vehicle("MJ20 FEV", "Toyota", "Corolla", 2020, 40000, 17000, "Hybrid", False, "toyota.png"),
    Vehicle("AF22 YEY", "Volkswagen", "Golf", 2022, 22000, 20000, "Petrol", True, "volkswagen.png"),
]

class VehicleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Vehicle Inventory Management System")
        self.root.geometry("1250x790")
        self.root.minsize(950, 650)
        self.root.configure(bg="#101827")
        try:
            vehicles = load_vehicles(DATA_FILE)
            if not vehicles:
                vehicles = SAMPLE_VEHICLES[:]
        except (ValueError, OSError):
            vehicles = SAMPLE_VEHICLES[:]
        self.inventory = Inventory(vehicles)
        self.photos = {}
        self.selected_registration = None
        self._style()
        self._build_ui()
        self.refresh()
        self.status.set("Inventory loaded. Select a vehicle or use the actions.")

    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#1d293b", foreground="#f4f7fb",
                        fieldbackground="#1d293b", rowheight=29, borderwidth=0)
        style.configure("Treeview.Heading", background="#24354b", foreground="white",
                        font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#176fc1")])

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#17263a", padx=22, pady=17)
        header.pack(fill="x")
        tk.Label(header, text="🚘  Vehicle Inventory Management System",
                 bg="#17263a", fg="white", font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(header, text="Manage dealership stock, search, update and sort vehicles",
                 bg="#17263a", fg="#b9c9dc", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 0))

        body = tk.Frame(self.root, bg="#101827", padx=16, pady=14)
        body.pack(fill="both", expand=True)

        actions = tk.Frame(body, bg="#17263a", padx=12, pady=12)
        actions.pack(side="left", fill="y", padx=(0, 12))
        tk.Label(actions, text="ACTIONS", bg="#17263a", fg="#9eb4cd",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 9))
        for label, command in [
            ("＋ Add vehicle", self.add_vehicle),
            ("✎ Update selected", self.update_vehicle),
            ("✕ Delete selected", self.delete_vehicle),
            ("↕ Sort by price", lambda: self.sort_vehicles("price")),
            ("↕ Sort by mileage", lambda: self.sort_vehicles("mileage")),
            ("⟳ Show all", self.refresh),
            ("▣ Save inventory", self.save),
        ]:
            tk.Button(actions, text=label, command=command, anchor="w",
                      bg="#1c70bd", fg="white", activebackground="#3189d8",
                      activeforeground="white", relief="flat", padx=12, pady=9,
                      font=("Segoe UI", 10), width=19).pack(fill="x", pady=4)

        content = tk.Frame(body, bg="#101827")
        content.pack(side="left", fill="both", expand=True)

        search_frame = tk.Frame(content, bg="#17263a", padx=12, pady=10)
        search_frame.pack(fill="x", pady=(0, 10))
        tk.Label(search_frame, text="Search registration:", bg="#17263a",
                 fg="white", font=("Segoe UI", 10)).pack(side="left")
        self.search_var = tk.StringVar()
        entry = tk.Entry(search_frame, textvariable=self.search_var, width=22,
                         font=("Segoe UI", 10), relief="flat")
        entry.pack(side="left", padx=9, ipady=5)
        entry.bind("<Return>", lambda event: self.search_vehicle())
        tk.Button(search_frame, text="Search", command=self.search_vehicle,
                  bg="#2385d1", fg="white", relief="flat", padx=15, pady=5).pack(side="left")
        tk.Button(search_frame, text="Clear", command=self.refresh,
                  bg="#42546a", fg="white", relief="flat", padx=12, pady=5).pack(side="left", padx=6)

        stats = tk.Frame(content, bg="#17263a", padx=12, pady=9)
        stats.pack(fill="x", pady=(0, 10))
        self.stats_label = tk.Label(stats, text="", bg="#17263a", fg="#dce8f5",
                                    font=("Segoe UI", 10, "bold"))
        self.stats_label.pack(anchor="w")

        self.cards = tk.Frame(content, bg="#101827")
        self.cards.pack(fill="both", expand=True)

        self.status = tk.StringVar()
        statusbar = tk.Label(self.root, textvariable=self.status, anchor="w",
                             bg="#17263a", fg="#b9c9dc", padx=14, pady=8)
        statusbar.pack(fill="x", side="bottom")

    def _selected(self):
        if not self.selected_registration:
            messagebox.showinfo("Select a vehicle", "Click a vehicle card first.")
            return None
        vehicle = self.inventory.get(self.selected_registration)
        if vehicle is None:
            self.selected_registration = None
            messagebox.showinfo("Select a vehicle", "That vehicle is no longer in the inventory.")
        return vehicle

    def _select_vehicle(self, registration):
        self.selected_registration = registration
        self.status.set(f"Selected {registration}. You can now update or delete it.")

    def refresh(self, vehicles=None):
        for child in self.cards.winfo_children():
            child.destroy()
        current = self.inventory.all_vehicles() if vehicles is None else vehicles
        available = sum(v.available for v in self.inventory.all_vehicles())
        self.stats_label.config(text=f"Total vehicles: {len(self.inventory)}     "
                                     f"Available: {available}     "
                                     f"Unavailable / sold: {len(self.inventory)-available}")
        if not current:
            tk.Label(self.cards, text="No vehicles found.", bg="#101827", fg="white",
                     font=("Segoe UI", 14)).pack(pady=30)
        else:
            for index, vehicle in enumerate(current):
                self._vehicle_card(vehicle, index)
        self.status.set(f"Showing {len(current)} vehicle(s).")

    def _vehicle_card(self, vehicle, index):
        selected = self.selected_registration == vehicle.registration
        card = tk.Frame(self.cards, bg="#1b2a3e", padx=10, pady=9,
                        highlightbackground="#36a3ff" if selected else "#34475f",
                        highlightthickness=2 if selected else 1, cursor="hand2")
        card.grid(row=index // 2, column=index % 2, sticky="nsew", padx=5, pady=5)
        card.bind("<Button-1>", lambda event, reg=vehicle.registration: self._select_vehicle(reg))
        self.cards.grid_columnconfigure(0, weight=1)
        self.cards.grid_columnconfigure(1, weight=1)
        photo_path = ASSET_DIR / vehicle.image
        if photo_path.exists():
            try:
                photo = tk.PhotoImage(file=str(photo_path))
                # Subsample to keep the card compact without external libraries.
                factor = max(1, photo.width() // 250)
                if factor > 1:
                    photo = photo.subsample(factor, factor)
                self.photos[vehicle.registration] = photo
                photo_label = tk.Label(card, image=photo, bg="#1b2a3e", cursor="hand2")
                photo_label.pack(fill="x")
                photo_label.bind("<Button-1>", lambda event, reg=vehicle.registration: self._select_vehicle(reg))
            except tk.TclError:
                pass
        name_label = tk.Label(card, text=f"{vehicle.make} {vehicle.model}",
                              bg="#1b2a3e", fg="white", font=("Segoe UI", 14, "bold"),
                              cursor="hand2")
        name_label.pack(anchor="w", pady=(7, 2))
        name_label.bind("<Button-1>", lambda event, reg=vehicle.registration: self._select_vehicle(reg))
        details = (f"{vehicle.registration}  |  {vehicle.year}  |  {vehicle.fuel_type}\n"
                   f"{vehicle.mileage:,} miles  |  £{vehicle.price:,.2f}\n"
                   f"{'Available' if vehicle.available else 'Unavailable / sold'}")
        details_label = tk.Label(card, text=details, bg="#1b2a3e", fg="#d2deec",
                                  justify="left", font=("Segoe UI", 10), cursor="hand2")
        details_label.pack(anchor="w")
        details_label.bind("<Button-1>", lambda event, reg=vehicle.registration: self._select_vehicle(reg))

    def _form(self, title, vehicle=None):
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.configure(bg="#17263a")
        dialog.transient(self.root)
        dialog.grab_set()
        fields = [
            ("Registration", "registration"), ("Make", "make"), ("Model", "model"),
            ("Year", "year"), ("Mileage", "mileage"), ("Price (£)", "price"),
            ("Fuel type", "fuel_type"), ("Image filename", "image"),
        ]
        entries = {}
        for row, (label, key) in enumerate(fields):
            tk.Label(dialog, text=label, bg="#17263a", fg="white").grid(
                row=row, column=0, sticky="w", padx=12, pady=6)
            entry = tk.Entry(dialog, width=28)
            entry.grid(row=row, column=1, padx=12, pady=6)
            if vehicle:
                entry.insert(0, str(getattr(vehicle, key)))
            elif key == "image":
                entry.insert(0, "default.png")
            entries[key] = entry
        available_var = tk.BooleanVar(value=vehicle.available if vehicle else True)
        tk.Checkbutton(dialog, text="Available", variable=available_var,
                       bg="#17263a", fg="white", selectcolor="#17263a",
                       activebackground="#17263a").grid(row=len(fields), column=1, sticky="w", padx=12)
        result = {"saved": False}
        def submit():
            try:
                values = {key: entry.get().strip() for key, entry in entries.items()}
                values["year"] = int(values["year"])
                values["mileage"] = int(values["mileage"])
                values["price"] = float(values["price"])
                values["available"] = available_var.get()
                if vehicle:
                    updated = self.inventory.update(vehicle.registration, **values)
                    if updated is None:
                        raise ValueError("Vehicle no longer exists.")
                else:
                    self.inventory.add(Vehicle(**values))
                result["saved"] = True
                dialog.destroy()
            except (ValueError, TypeError) as error:
                messagebox.showerror("Invalid vehicle details", str(error), parent=dialog)
        tk.Button(dialog, text="Save", command=submit, bg="#2186d1", fg="white",
                  relief="flat", padx=18, pady=7).grid(
                      row=len(fields)+1, column=0, columnspan=2, pady=12)
        self.root.wait_window(dialog)
        return result["saved"]

    def add_vehicle(self):
        if self._form("Add vehicle"):
            self.refresh()
            self.status.set("Vehicle added.")

    def update_vehicle(self):
        vehicle = self._selected()
        if vehicle and self._form("Update vehicle", vehicle):
            self.refresh()
            self.status.set("Vehicle updated.")

    def delete_vehicle(self):
        vehicle = self._selected()
        if vehicle and messagebox.askyesno("Confirm deletion",
                                           f"Delete {vehicle.registration}?"):
            self.inventory.delete(vehicle.registration)
            self.refresh()
            self.status.set("Vehicle deleted.")

    def search_vehicle(self):
        registration = self.search_var.get().strip()
        vehicle = self.inventory.get(registration)
        self.refresh([vehicle] if vehicle else [])
        self.status.set("Vehicle found." if vehicle else "No matching registration found.")

    def sort_vehicles(self, field):
        self.refresh(self.inventory.sort(field))
        self.status.set(f"Vehicles sorted by {field} using merge sort.")

    def save(self):
        try:
            save_vehicles(self.inventory.all_vehicles(), DATA_FILE)
            self.status.set(f"Saved {len(self.inventory)} vehicle(s) to {DATA_FILE.name}.")
            messagebox.showinfo("Saved", "Vehicle inventory saved successfully.")
        except OSError as error:
            messagebox.showerror("Save failed", str(error))

def main():
    root = tk.Tk()
    VehicleApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
