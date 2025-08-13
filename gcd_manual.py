def calc_specific_capacitance(current, delta_time, mass, voltage_window):
    if mass == 0 or voltage_window == 0:
        raise ValueError("Mass and voltage window must be non-zero values.")
    return (current * delta_time) / (mass * voltage_window)

def calc_specific_capacity(current, delta_time, mass):
    if mass == 0:
        raise ValueError("Mass must be non-zero value.")
    return (current * delta_time) / mass

def process_manual_input():
    print("\n--- Manual Mode ---")

    print("\nSelect Calculation Mode:")
    print("1. Specific Capacitance (F/g)")
    print("2. Specific Capacity (C/g)")
    calc_mode = input("Enter 1 or 2: ").strip()

    current = float(input("Enter current: "))
    current_unit = input("Is the current in (A) or (mA)? ").strip().lower()
    if current_unit == 'ma':
        current /= 1000  # Convert to A

    delta_time = float(input("Enter discharge time (s): "))

    mass = float(input("Enter active material mass: "))
    mass_unit = input("Is the mass in (g) or (mg)? ").strip().lower()
    if mass_unit == 'mg':
        mass /= 1000  # Convert to g

    if calc_mode == "1":
        voltage_window = float(input("Enter voltage window (V): "))
        result = calc_specific_capacitance(current, delta_time, mass, voltage_window)
        print(f"\nSpecific Capacitance: {result:.2f} F/g")
    elif calc_mode == "2":
        result = calc_specific_capacity(current, delta_time, mass)
        print(f"\nSpecific Capacity: {result:.2f} C/g")
    else:
        print("Invalid calculation mode selected.")
