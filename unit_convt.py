import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys

# Conversion tables (base units: length=m, mass=kg, volume=L, area=m^2, pressure=Pa, energy=J, power=W, velocity=m/s)
UNITS = {
    "Length": {
        "m": 1.0,
        "km": 1000.0,
        "cm": 0.01,
        "mm": 0.001,
        "µm": 1e-6,
        "nm": 1e-9,
        "mi": 1609.344,
        "yd": 0.9144,
        "ft": 0.3048,
        "in": 0.0254,
        "ly": 9.4607304725808e15,
        "nmi": 1852.0,
        "AU": 1.495978707e11,
    },
    "Mass": {
        "kg": 1.0,
        "g": 0.001,
        "lb": 0.45359237,
        "oz": 0.028349523125,
        "u": 1.66053906660e-27,
        "m_p": 1.67262192369e-27,
        "m_n": 1.67492749804e-27,
        "m_e": 9.1093837015e-31,
    },
    "Volume": {
        "L": 1.0,
        "mL": 0.001,
        "m^3": 1000.0,  # 1 m^3 = 1000 L
        "gal": 3.785411784,  # US gallon in liters
    },
    "Area": {
        "cm^2": 0.0001,
        "mm^2": 1e-6,
        "m^2": 1.0,
        "km^2": 1e6,
        "ha": 10000.0,
    },
    "Temperature": {
        # handled specially
        "C": "C",
        "K": "K",
        "F": "F",
    },
    "Pressure": {
        "Pa": 1.0,
        "atm": 101325.0,
        "mmHg": 133.322387415,
        "kgf/cm^2": 98066.5,
    },
    "Energy/Power": {
        # split handling: energy units (J, kWh) vs power units (W, kW, hp)
        "J": ("energy", 1.0),
        "kWh": ("energy", 3.6e6),
        "W": ("power", 1.0),
        "kW": ("power", 1000.0),
        "hp": ("power", 745.699872),
    },
    "Velocity": {
        "m/s": 1.0,
        "km/h": 1.0 / 3.6,
    },
}

CATEGORY_LIST = list(UNITS.keys())


def convert_value(category, from_u, to_u, value):
    try:
        val = float(value)
    except ValueError:
        raise ValueError("Input value is not a number")

    if category == "Temperature":
        return convert_temperature(from_u, to_u, val)

    if category == "Energy/Power":
        from_meta = UNITS[category][from_u]
        to_meta = UNITS[category][to_u]
        if from_meta[0] != to_meta[0]:
            raise ValueError("Cannot convert between energy and power units")
        # convert to base (J for energy, W for power)
        base_from = from_meta[1]
        base_to = to_meta[1]
        return val * (base_from / base_to)

    # generic factor-based conversion: all units map to a common base
    factor_from = UNITS[category][from_u]
    factor_to = UNITS[category][to_u]
    return val * (factor_from / factor_to)


def convert_temperature(frm, to, v):
    # convert frm -> K -> to
    if frm == to:
        return v
    if frm == "C":
        k = v + 273.15
    elif frm == "K":
        k = v
    elif frm == "F":
        k = (v - 32) * 5.0 / 9.0 + 273.15
    else:
        raise ValueError("Unknown temperature unit")

    if to == "K":
        return k
    if to == "C":
        return k - 273.15
    if to == "F":
        return (k - 273.15) * 9.0 / 5.0 + 32
    raise ValueError("Unknown temperature unit")


def resource_path(relative_path):
    """Return absolute path, works for dev and for PyInstaller bundles."""
    try:
        base_path = sys._MEIPASS  # PyInstaller temporary folder
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class UnitConverterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Unit Converter")
        self.resizable(False, False)
        self._icon_img = None
        self.set_icon()   # <-- new: load icon before building UI
        self.create_widgets()

    def create_widgets(self):
        frm = ttk.Frame(self, padding=12)
        frm.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frm, text="Category:").grid(row=0, column=0, sticky="w")
        self.category_cb = ttk.Combobox(frm, values=CATEGORY_LIST, state="readonly")
        self.category_cb.grid(row=0, column=1, columnspan=3, sticky="ew", padx=6)
        self.category_cb.bind("<<ComboboxSelected>>", self.on_category)

        ttk.Label(frm, text="Value:").grid(row=1, column=0, sticky="w", pady=(8, 0))
        self.value_var = tk.StringVar()
        self.value_entry = ttk.Entry(frm, textvariable=self.value_var)
        self.value_entry.grid(row=1, column=1, sticky="ew", padx=6, pady=(8, 0))

        ttk.Label(frm, text="From:").grid(row=2, column=0, sticky="w", pady=(8, 0))
        self.from_cb = ttk.Combobox(frm, state="readonly")
        self.from_cb.grid(row=2, column=1, sticky="ew", padx=6, pady=(8, 0))

        swap_btn = ttk.Button(frm, text="⇄", width=3, command=self.swap_units)
        swap_btn.grid(row=2, column=2, pady=(8, 0))

        ttk.Label(frm, text="To:").grid(row=3, column=0, sticky="w", pady=(8, 0))
        self.to_cb = ttk.Combobox(frm, state="readonly")
        self.to_cb.grid(row=3, column=1, sticky="ew", padx=6, pady=(8, 0))

        convert_btn = ttk.Button(frm, text="Convert", command=self.on_convert)
        convert_btn.grid(row=4, column=1, columnspan=2, pady=(12, 0))

        self.result_var = tk.StringVar(value="")
        ttk.Label(frm, text="Result:").grid(row=5, column=0, sticky="w", pady=(8, 0))
        self.result_lbl = ttk.Label(frm, textvariable=self.result_var, foreground="blue")
        self.result_lbl.grid(row=5, column=1, columnspan=3, sticky="w", padx=6, pady=(8, 0))

        # quick defaults
        self.category_cb.set("Length")
        self.on_category()

    def on_category(self, event=None):
        cat = self.category_cb.get()
        units = list(UNITS[cat].keys())
        # for Energy/Power, show keys plainly
        self.from_cb["values"] = units
        self.to_cb["values"] = units
        # pick reasonable defaults
        self.from_cb.set(units[0])
        self.to_cb.set(units[1] if len(units) > 1 else units[0])
        self.result_var.set("")

    def swap_units(self):
        a = self.from_cb.get()
        b = self.to_cb.get()
        self.from_cb.set(b)
        self.to_cb.set(a)

    def on_convert(self):
        cat = self.category_cb.get()
        frm = self.from_cb.get()
        to = self.to_cb.get()
        val = self.value_var.get().strip()
        if not frm or not to:
            messagebox.showwarning("Missing units", "Please select both From and To units.")
            return
        if val == "":
            messagebox.showwarning("Missing value", "Please enter a value to convert.")
            return
        try:
            res = convert_value(cat, frm, to, val)
        except Exception as e:
            messagebox.showerror("Conversion error", str(e))
            return
        # format result
        if isinstance(res, float):
            # show up to 12 significant digits, trim trailing zeros
            s = f"{res:.12g}"
        else:
            s = str(res)
        self.result_var.set(s)

    def set_icon(self):
        # load icon.ico (preferred on Windows) or fallback to icon.png
        ico = resource_path("icon.ico")
        png = resource_path("icon.png")
        try:
            if os.path.exists(ico):
                # Windows: use .ico
                self.iconbitmap(ico)
            elif os.path.exists(png):
                # PNG: needs Tk 8.6+, keep reference to avoid GC
                img = tk.PhotoImage(file=png)
                try:
                    self.iconphoto(True, img)
                except Exception:
                    self.iconphoto(False, img)
                self._icon_img = img
        except Exception:
            # don't crash if icon fails to load
            pass


if __name__ == "__main__":
    app = UnitConverterApp()
    app.mainloop()
