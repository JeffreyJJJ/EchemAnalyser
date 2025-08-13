import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def read_cv_file(filepath):
    """Reads a CV CSV file with two columns: potential, current."""
    df = pd.read_csv(filepath, header=None, names=["Potential", "Current"])
    return df

def get_capacitive_current_at_potential(df, potential, tolerance=0.001):
    """
    Get capacitive current near the specified potential within a tolerance.
    Takes the mean of forward and backward sweep currents.
    """
    matches = df[(df["Potential"] >= potential - tolerance) & (df["Potential"] <= potential + tolerance)]
    if matches.empty:
        raise ValueError(f"Potential around {potential} V (±{tolerance} V) not found in file.")
    
    half = len(matches) // 2
    if half == 0:
        raise ValueError(f"Potential around {potential} V (±{tolerance} V) not found in both sweeps.")
    
    forward_curr = matches["Current"].iloc[0:half].mean()
    reverse_curr = matches["Current"].iloc[half:].mean()
    
    cap_current = abs(reverse_curr - forward_curr) / 2
    return cap_current

def calculate_cdl(file_scanrate_list, potential):
    """
    file_scanrate_list: list of (filepath, scanrate in mV/s)
    potential: float, in volts
    """
    scan_rates = []
    cap_currents = []

    for filepath, scanrate_mv in file_scanrate_list:
        scanrate_v = scanrate_mv / 1000.0  # Convert mV/s to V/s
        df = read_cv_file(filepath)
        cap_current = get_capacitive_current_at_potential(df, potential)
        scan_rates.append(scanrate_v)
        cap_currents.append(cap_current)

    # Linear regression (y = m x + b)
    m, b = np.polyfit(scan_rates, cap_currents, 1)

    # Cdl = slope in mF (if current is in mA)
    cdl_value = m  # slope in mF
    return cdl_value, scan_rates, cap_currents

def plot_cv_files(file_scanrate_list):
    """Plots CV curves and allows user to select potential."""
    plt.figure()
    for filepath, scanrate_mv in file_scanrate_list:
        df = read_cv_file(filepath)
        plt.plot(df["Potential"], df["Current"], label=f"{scanrate_mv} mV/s")
    plt.xlabel("Potential (V)")
    plt.ylabel("Current (mA)")
    plt.legend()
    plt.title("Select Potential from Plot")
    plt.grid(True)  # Grid enabled
    
    coords = plt.ginput(1)[0]
    plt.close()
    return coords[0]

def plot_cdl(scan_rates, cap_currents, cdl_value):
    """Plots capacitive current vs scan rate."""
    plt.figure()
    plt.scatter(scan_rates, cap_currents, color="blue", label="Data")
    m, b = np.polyfit(scan_rates, cap_currents, 1)
    x_fit = np.linspace(min(scan_rates), max(scan_rates), 100)
    y_fit = m * x_fit + b
    plt.plot(x_fit, y_fit, color="red", label=f"Fit: slope={m:.4f} mF")
    plt.xlabel("Scan Rate (V/s)")
    plt.ylabel("Capacitive Current (mA)")
    plt.legend()
    plt.title(f"Cdl = {cdl_value:.4f} mF")
    plt.grid(True)  # Grid enabled
    plt.show()
