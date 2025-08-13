import numpy as np

def integrate_current(voltage, current):
    """Numerically integrate current over voltage using trapezoidal rule"""
    # Use signed current, not absolute value
    return np.trapezoid(current, voltage)

# ---------- SPECIFIC CAPACITANCE ----------

def cv_specific_capacitance_gravimetric(voltage, current, scan_rate, mass):
    integral = integrate_current(voltage, current)
    return integral / (2 * mass * scan_rate)

def cv_specific_capacitance_areal(voltage, current, scan_rate, area):
    integral = integrate_current(voltage, current)
    return integral / (2 * area * scan_rate)

def cv_specific_capacitance_volumetric(voltage, current, scan_rate, volume):
    integral = integrate_current(voltage, current)
    return integral / (2 * volume * scan_rate)

# ---------- SPECIFIC CAPACITY ----------

def cv_specific_capacity_gravimetric(voltage, current, scan_rate, mass):
    integral = integrate_current(voltage, current)
    return integral / (scan_rate * mass)

def cv_specific_capacity_areal(voltage, current, scan_rate, area):
    integral = integrate_current(voltage, current)
    return integral / (scan_rate * area)

def cv_specific_capacity_volumetric(voltage, current, scan_rate, volume):
    integral = integrate_current(voltage, current)
    return integral / (scan_rate * volume)

# ---------- CSV READER ----------

def read_cv_csv(filepath):
    """
    Reads CSV file and returns voltage and current arrays.
    Assumes two-column CSV with Voltage (V), Current (A).
    """
    data = np.loadtxt(filepath, delimiter=",", skiprows=1)
    voltage = data[:, 0]
    current = data[:, 1]
    return voltage, current

# ---------- PROCESS CSV INPUT FOR CLI ----------

def process_csv_input():
    filepath = input("Enter path to CV CSV file: ").strip()
    scan_rate = float(input("Enter scan rate (V/s): "))
    mode = input("Calculation mode (Capacitance/Capacity): ").strip().lower()
    unit = input("Unit type (gravimetric/areal/volumetric): ").strip().lower()
    value = float(input(f"Enter {unit} value (mass in g / area in cm^2 / volume in cm^3): "))

    voltage, current = read_cv_csv(filepath)

    if mode == "capacitance":
        if unit == "gravimetric":
            result = cv_specific_capacitance_gravimetric(voltage, current, scan_rate, value)
        elif unit == "areal":
            result = cv_specific_capacitance_areal(voltage, current, scan_rate, value)
        elif unit == "volumetric":
            result = cv_specific_capacitance_volumetric(voltage, current, scan_rate, value)
        else:
            raise ValueError("Invalid unit type")
        print(f"Specific Capacitance ({unit}): {result:.4f} F/unit")
    elif mode == "capacity":
        if unit == "gravimetric":
            result = cv_specific_capacity_gravimetric(voltage, current, scan_rate, value)
        elif unit == "areal":
            result = cv_specific_capacity_areal(voltage, current, scan_rate, value)
        elif unit == "volumetric":
            result = cv_specific_capacity_volumetric(voltage, current, scan_rate, value)
        else:
            raise ValueError("Invalid unit type")
        print(f"Specific Capacity ({unit}): {result:.4f} C/unit")
    else:
        raise ValueError("Invalid calculation mode")
