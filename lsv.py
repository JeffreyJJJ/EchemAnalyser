import pandas as pd

def convert_reference_potential(df, from_ref, to_ref, pH):
    """
    Convert measured potential to desired reference (SHE or RHE).
    
    Parameters:
        df (pd.DataFrame): DataFrame with first column = Potential (V), second column = Current (A)
        from_ref (str): Reference electrode used during measurement.
        to_ref (str): Target reference ("SHE" or "RHE").
        pH (float): Electrolyte pH (used only if to_ref is "RHE").
    
    Returns:
        pd.DataFrame: DataFrame with ["Corrected Potential", "Current (mA)"]
    """

    # Standard electrode potentials vs SHE
    reference_data = {
        "Ag/AgCl (3M KCl)": 0.210,
        "Ag/AgCl (Sat. KCl)": 0.197,
        "SCE": 0.241,
        "Hg/HgO": 0.098,
        "SHE": 0.0,
    }

    if from_ref not in reference_data:
        raise ValueError(f"Unsupported reference electrode: {from_ref}")
    if to_ref not in ["SHE", "RHE"]:
        raise ValueError(f"Target reference must be 'SHE' or 'RHE'")

    # Step 1: Read columns
    potential = df.iloc[:, 0].astype(float)
    current = df.iloc[:, 1].astype(float)

    # Step 2: Convert to SHE
    potential_vs_SHE = potential + reference_data[from_ref]

    # Step 3: Convert to target reference
    if to_ref == "RHE":
        corrected_potential = potential_vs_SHE + 0.059 * pH
    else:  # SHE
        corrected_potential = potential_vs_SHE

    # Step 4: Final DataFrame
    df = df.copy()
    df["Corrected Potential"] = corrected_potential
    df["Current (mA)"] = current * 1000  # Convert A to mA

    return df[["Corrected Potential", "Current (mA)"]]

def calculate_overpotential(df, desired_current_mA, thermo_potential, reaction_type="HER", max_diff=0.5):
    """
    Calculate overpotential at a specific current.

    Parameters:
        df (pd.DataFrame): DataFrame with ["Corrected Potential", "Current (mA)"]
        desired_current_mA (float): Target current in mA (always positive input)
        thermo_potential (float): Thermodynamic potential for HER/OER/custom
        reaction_type (str): "HER", "OER", or "custom"
        max_diff (float): max allowed difference in mA between actual and desired current

    Returns:
        dict: {
            "desired_current": float,
            "overpotential": float
        }

    Raises:
        ValueError: If desired current not found within ±max_diff mA
    """
    if df.empty:
        raise ValueError("DataFrame is empty.")

    # Apply sign convention based on reaction type
    if reaction_type == "HER":
        target_current = -abs(desired_current_mA)
    elif reaction_type == "OER":
        target_current = abs(desired_current_mA)
    else:  # custom
        target_current = desired_current_mA  # Use as-is

    # Find rows where current is within ±max_diff of target_current
    df["Current Diff"] = (df["Current (mA)"] - target_current).abs()
    close_points = df[df["Current Diff"] <= max_diff]

    if close_points.empty:
        raise ValueError(f"Desired current {target_current:.3f} mA not found within ±{max_diff} mA in data.")

    # Pick the closest row
    closest_row = close_points.loc[close_points["Current Diff"].idxmin()]

    applied_potential = closest_row["Corrected Potential"]
    overpotential = ((applied_potential - thermo_potential)*1000)  # signed overpotential

    return {
        "desired_current": desired_current_mA,
        "overpotential": abs(overpotential)
    }
