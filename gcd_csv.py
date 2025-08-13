import pandas as pd

def read_gcd_csv(filepath):
    """Reads a CSV file and returns time and voltage as arrays."""
    data = pd.read_csv(filepath)
    time = data.iloc[:, 0].values
    voltage = data.iloc[:, 1].values
    return time, voltage

def extract_discharge_time(time, voltage):
    """Finds delta_t between Vmax and Vdischarge."""
    vmax_index = voltage.argmax()
    v_discharge_index = len(voltage) - 1  # Assumes discharge ends at the end
    delta_t = time[v_discharge_index] - time[vmax_index]
    return delta_t

def calc_specific_capacitance(current, delta_time, mass, voltage_window):
    if mass == 0 or voltage_window == 0:
        raise ValueError("Mass and voltage window must be non-zero values.")
    return (current * delta_time) / (mass * voltage_window)

def calc_specific_capacity(current, delta_time, mass):
    if mass == 0:
        raise ValueError("Mass must be non-zero value.")
    return (current * delta_time) / mass

def process_csv_input():
    print("\n--- Auto Mode ---")

    print("\nSelect Calculation Mode:")
    print("1. Specific Capacitance (F/g)")
    print("2. Specific Capacity (C/g)")
    calc_mode = input("Enter 1 or 2: ").strip()

    file_path = input("Enter path to CSV file: ").strip().strip('"')

    current = float(input("Enter current: "))
    current_unit = input("Is the current in (A) or (mA)? ").strip().lower()
    if current_unit == 'ma':
        current /= 1000  # Convert to Amperes

    mass = float(input("Enter active material mass: "))
    mass_unit = input("Is the mass in (g) or (mg)? ").strip().lower()
    if mass_unit == 'mg':
        mass /= 1000  # Convert to grams

    time, voltage = read_gcd_csv(file_path)
    delta_t = extract_discharge_time(time, voltage)
    print(f"\nDischarge Time extracted: {delta_t:.2f} s")

    if calc_mode == "1":
        voltage_window = float(input("Enter voltage window (V): "))
        result = calc_specific_capacitance(current, delta_t, mass, voltage_window)
        print(f"\nSpecific Capacitance: {result:.2f} F/g")
    elif calc_mode == "2":
        result = calc_specific_capacity(current, delta_t, mass)
        print(f"\nSpecific Capacity: {result:.2f} C/g")
    else:
        print("Invalid calculation mode selected.")