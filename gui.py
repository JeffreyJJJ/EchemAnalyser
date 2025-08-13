import customtkinter as ctk
import customtkinter
import tkinter as tk 
from tkinter import filedialog, messagebox
import matplotlib.pyplot as plt
import numpy as np
from tkinter import filedialog as fd
import pandas as pd
from lsv import convert_reference_potential, calculate_overpotential
from gcd_manual import calc_specific_capacitance, calc_specific_capacity
from gcd_csv import read_gcd_csv, extract_discharge_time
from cv_csv import (
    read_cv_csv,
    cv_specific_capacitance_gravimetric,
    cv_specific_capacitance_areal,
    cv_specific_capacitance_volumetric,
    cv_specific_capacity_gravimetric,
    cv_specific_capacity_areal,
    cv_specific_capacity_volumetric,
)
import matplotlib.pyplot as plt
import clipboard
from cdl import calculate_cdl, plot_cdl, plot_cv_files

# Set appearance and theme
ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("dark-blue")

FONT = ("Times New Roman", 17, "bold")
FONT1 = ("Times New Roman", 20, "bold")
RESULT_FONT = ("Times New Roman", 22, "bold")

class HomeScreen(ctk.CTkFrame):
    def __init__(self, master, gcd_callback, cv_callback, lsv_callback, cdl_callback):
        super().__init__(master)
        self.pack(fill="both", expand=True)

        self.gcd_callback = gcd_callback
        self.cv_callback = cv_callback
        self.lsv_callback = lsv_callback
        self.cdl_callback = cdl_callback

        title = ctk.CTkLabel(self, text="EChemAnalyzer", font=("Helvetica", 28, "bold"))
        title.pack(pady=(150,10))

        # Grid layout container
        grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        grid_frame.pack(pady=20, expand=True)

        # Button style
        btn_style = {
            "width": 200,
            "height": 100,
            "font": ("Helvetica", 16, "bold"),
            "corner_radius": 12
        }

        # First row: GCD & CV
        self.btn_gcd = ctk.CTkButton(grid_frame, text="GCD Analysis", command=self.gcd_callback, **btn_style)
        self.btn_gcd.grid(row=0, column=0, padx=20, pady=20)

        self.btn_cv = ctk.CTkButton(grid_frame, text="CV Analysis", command=self.cv_callback, **btn_style)
        self.btn_cv.grid(row=0, column=1, padx=20, pady=20)

        # Second row: LSV & Cdl
        self.btn_lsv = ctk.CTkButton(grid_frame, text="LSV Analysis", command=self.lsv_callback, **btn_style)
        self.btn_lsv.grid(row=1, column=0, padx=20, pady=20)

        self.btn_cdl = ctk.CTkButton(grid_frame, text="Cdl Analysis", command=self.cdl_callback, **btn_style)
        self.btn_cdl.grid(row=1, column=1, padx=20, pady=20)
class GCDFrame(ctk.CTkFrame):
    def __init__(self, master, back_callback):
        super().__init__(master)
        self.pack(fill="both", expand=True)
        self.master = master
        self.back_callback = back_callback

        self.btn_back = ctk.CTkButton(self, text="←", width=60, command=self.back_callback, font=("Times New Roman", 18))
        self.btn_back.place(x=10, y=10)

        self.label_mode = ctk.CTkLabel(self, text="Select Input Mode:", font=FONT)
        self.label_mode.pack(pady=(40, 5))
        self.input_mode = ctk.CTkOptionMenu(self, values=["Manual Mode", "Auto Mode"], command=self.update_mode_fields, font=FONT)
        self.input_mode.set("Manual Mode")
        self.input_mode.pack()

        self.label_calc = ctk.CTkLabel(self, text="Select Calculation Mode:", font=FONT)
        self.label_calc.pack(pady=(20, 5))
        self.calc_mode = ctk.CTkOptionMenu(self, values=["Specific Capacitance", "Specific Capacity"], command=self.update_mode_fields, font=FONT)
        self.calc_mode.set("Specific Capacitance")
        self.calc_mode.pack()

       # Output container with refresh button and output frame (CV-style)
        self.output_container = ctk.CTkFrame(self, fg_color="transparent")
        self.output_container.pack(pady=(30, 5), fill="x", padx=10)

        # Output frame styled like CV frame: white background, blue border
        self.output_frame = ctk.CTkFrame(self.output_container, fg_color="white", border_width=2, border_color="#3B82F6")
        self.output_frame.pack(side="left", fill="x", expand=True)

        # Result label centered inside the output frame
        self.output_label = ctk.CTkLabel(self.output_frame, text="", font=RESULT_FONT, text_color="darkblue")
        self.output_label.pack(padx=10, pady=10, anchor="center")

        # Refresh button beside output frame
        self.btn_refresh = ctk.CTkButton(self.output_container, text="⟲", width=40, command=self.refresh_all, font=("Times New Roman", 16))
        self.btn_refresh.pack(side="left", padx=5, pady=10)



        self.input_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.input_frame.pack(fill="both", expand=True, padx=10)

        self.manual_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        self.create_manual_inputs()

        self.csv_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        self.create_csv_inputs()

        self.calc_button = ctk.CTkButton(self, text="Calculate", command=self.calculate, font=FONT1, width=350, height=50)
        self.calc_button.pack(pady=(10, 30))  # moved a bit up from bottom border

        self.update_mode_fields()

    def refresh_all(self):
        # Clear manual inputs
        self.entry_current.delete(0, ctk.END)
        self.entry_time.delete(0, ctk.END)
        self.entry_mass.delete(0, ctk.END)
        self.entry_voltage.delete(0, ctk.END)

        # Clear CSV inputs
        self.entry_filepath.delete(0, ctk.END)
        self.entry_csv_current.delete(0, ctk.END)
        self.entry_csv_mass.delete(0, ctk.END)
        self.csv_info_label.configure(text="")

        # Reset OptionMenus to default values
        self.current_unit.set("mA")
        self.mass_unit.set("mg")
        self.voltage_unit.set("mV")
        self.csv_current_unit.set("mA")
        self.csv_mass_unit.set("mg")

        self.input_mode.set("Manual Mode")
        self.calc_mode.set("Specific Capacitance")
        self.update_mode_fields()

        # Clear output label
        self.output_label.configure(text="")

    def create_manual_inputs(self):
        # Current
        self.label_current = ctk.CTkLabel(self.manual_frame, text="Current:", font=FONT)
        self.label_current.pack(anchor="w")
        self.manual_current_frame = ctk.CTkFrame(self.manual_frame, fg_color="transparent")
        self.manual_current_frame.pack(fill="x", pady=(0, 10))
        self.entry_current = ctk.CTkEntry(self.manual_current_frame, font=FONT)
        self.entry_current.pack(side="left", fill="x", expand=True)
        self.current_unit = ctk.CTkOptionMenu(self.manual_current_frame, values=["A", "mA"], font=FONT)
        self.current_unit.set("mA")
        self.current_unit.pack(side="left", padx=5)

        # Mass
        self.label_mass = ctk.CTkLabel(self.manual_frame, text="Active material mass:", font=FONT)
        self.label_mass.pack(anchor="w")
        self.manual_mass_frame = ctk.CTkFrame(self.manual_frame, fg_color="transparent")
        self.manual_mass_frame.pack(fill="x", pady=(0, 10))
        self.entry_mass = ctk.CTkEntry(self.manual_mass_frame, font=FONT)
        self.entry_mass.pack(side="left", fill="x", expand=True)
        self.mass_unit = ctk.CTkOptionMenu(self.manual_mass_frame, values=["g", "mg"], font=FONT)
        self.mass_unit.set("mg")
        self.mass_unit.pack(side="left", padx=5)

        # Voltage window
        self.label_voltage = ctk.CTkLabel(self.manual_frame, text="Voltage window:", font=FONT)
        self.label_voltage.pack(anchor="w")
        self.manual_voltage_frame = ctk.CTkFrame(self.manual_frame, fg_color="transparent")
        self.manual_voltage_frame.pack(fill="x", pady=(0, 10))
        self.entry_voltage = ctk.CTkEntry(self.manual_voltage_frame, font=FONT)
        self.entry_voltage.pack(side="left", fill="x", expand=True)
        self.voltage_unit = ctk.CTkOptionMenu(self.manual_voltage_frame, values=["V", "mV"], font=FONT)
        self.voltage_unit.set("mV")
        self.voltage_unit.pack(side="left", padx=5)

        # Discharge time
        self.label_time = ctk.CTkLabel(self.manual_frame, text="Discharge time (s):", font=FONT)
        self.label_time.pack(anchor="w")
        self.entry_time = ctk.CTkEntry(self.manual_frame, font=FONT)
        self.entry_time.pack(fill="x", pady=(0, 10))


    def create_csv_inputs(self):
        # CSV filepath
        self.label_filepath = ctk.CTkLabel(self.csv_frame, text="CSV file path:", font=FONT)
        self.label_filepath.pack(anchor="w", pady=(0,5))
        self.filepath_frame = ctk.CTkFrame(self.csv_frame, fg_color="transparent")
        self.filepath_frame.pack(fill="x", pady=(0,10))
        self.entry_filepath = ctk.CTkEntry(self.filepath_frame, font=FONT)
        self.entry_filepath.pack(side="left", fill="x", expand=True)
        self.btn_browse = ctk.CTkButton(self.filepath_frame, text="Browse", width=140, command=self.browse_file, font=FONT)
        self.btn_browse.pack(side="left", padx=5)

        # Current input + unit
        self.label_csv_current = ctk.CTkLabel(self.csv_frame, text="Current:", font=FONT)
        self.label_csv_current.pack(anchor="w")
        self.csv_current_frame = ctk.CTkFrame(self.csv_frame, fg_color="transparent")
        self.csv_current_frame.pack(fill="x", pady=(0, 10))
        self.entry_csv_current = ctk.CTkEntry(self.csv_current_frame, font=FONT)
        self.entry_csv_current.pack(side="left", fill="x", expand=True)
        self.csv_current_unit = ctk.CTkOptionMenu(self.csv_current_frame, values=["A", "mA"], font=FONT)
        self.csv_current_unit.set("mA")
        self.csv_current_unit.pack(side="left", padx=5)

        # Mass input + unit
        self.label_csv_mass = ctk.CTkLabel(self.csv_frame, text="Active material mass:", font=FONT)
        self.label_csv_mass.pack(anchor="w")
        self.csv_mass_frame = ctk.CTkFrame(self.csv_frame, fg_color="transparent")
        self.csv_mass_frame.pack(fill="x", pady=(0, 10))
        self.entry_csv_mass = ctk.CTkEntry(self.csv_mass_frame, font=FONT)
        self.entry_csv_mass.pack(side="left", fill="x", expand=True)
        self.csv_mass_unit = ctk.CTkOptionMenu(self.csv_mass_frame, values=["g", "mg"], font=FONT)
        self.csv_mass_unit.set("mg")
        self.csv_mass_unit.pack(side="left", padx=5)

        self.csv_info_label = ctk.CTkLabel(self.csv_frame, text="", wraplength=480, font=FONT, anchor="w")
        self.csv_info_label.pack(anchor="w", pady=(10, 0))

    def browse_file(self):
        filename = filedialog.askopenfilename(title="Select CSV file", filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if filename:
            self.entry_filepath.delete(0, ctk.END)
            self.entry_filepath.insert(0, filename)
            try:
                time, voltage = read_gcd_csv(filename)
                delta_time = extract_discharge_time(time, voltage)
                voltage_window = max(voltage) - min(voltage)
                self.csv_info_label.configure(text=f"Extracted Time: {delta_time:.2f} s\nVoltage Window: {voltage_window:.2f} V")
            except Exception as e:
                self.csv_info_label.configure(text=f"Error reading file: {e}")

    def update_mode_fields(self, _=None):
        self.manual_frame.pack_forget()
        self.csv_frame.pack_forget()
        mode = self.input_mode.get()
        if mode == "Manual Mode":
            self.manual_frame.pack(fill="x", pady=10)
            if self.calc_mode.get() == "Specific Capacitance":
                self.label_voltage.pack(anchor="w")
                self.manual_voltage_frame.pack(fill="x", pady=(0,10))
            else:
                self.label_voltage.pack_forget()
                self.manual_voltage_frame.pack_forget()
        else:
            self.csv_frame.pack(fill="x", pady=10)

    def calculate(self):
        try:
            calc_mode = self.calc_mode.get()
            mode = self.input_mode.get()

            if mode == "Manual Mode":
                if not self.entry_current.get() or not self.entry_time.get() or not self.entry_mass.get():
                    raise ValueError("Please enter all required fields.")
                current = float(self.entry_current.get())
                if self.current_unit.get() == "mA":
                    current /= 1000
                delta_time = float(self.entry_time.get())
                mass = float(self.entry_mass.get())
                if self.mass_unit.get() == "mg":
                    mass /= 1000

                voltage_unit_factor = 1
                if self.voltage_unit.get() == "mV":
                    voltage_unit_factor = 0.001

                if calc_mode == "Specific Capacitance":
                    voltage_window = float(self.entry_voltage.get()) * voltage_unit_factor
                    result = calc_specific_capacitance(current, delta_time, mass, voltage_window)
                    self.output_label.configure(text=f"Specific Capacitance: {result:.2f} F/g", text_color="darkblue")
                else:
                    result = calc_specific_capacity(current, delta_time, mass)
                    self.output_label.configure(text=f"Specific Capacity: {result:.2f} C/g", text_color="darkblue")

            else:
                filepath = self.entry_filepath.get()
                if not filepath:
                    raise ValueError("Please select a CSV file.")

                current = float(self.entry_csv_current.get())
                if self.csv_current_unit.get() == "mA":
                    current /= 1000
                mass = float(self.entry_csv_mass.get())
                if self.csv_mass_unit.get() == "mg":
                    mass /= 1000

                time, voltage = read_gcd_csv(filepath)
                delta_time = extract_discharge_time(time, voltage)

                if calc_mode == "Specific Capacitance":
                    voltage_window = max(voltage) - min(voltage)
                    result = calc_specific_capacitance(current, delta_time, mass, voltage_window)
                    self.output_label.configure(text=f"Specific Capacitance: {result:.2f} F/g", text_color="darkblue")
                else:
                    result = calc_specific_capacity(current, delta_time, mass)
                    self.output_label.configure(text=f"Specific Capacity: {result:.2f} C/g", text_color="darkblue")

        except Exception as e:
            messagebox.showerror("Error", str(e))
class CVFrame(ctk.CTkFrame):
    def __init__(self, master, back_callback):
        super().__init__(master)
        self.pack(fill="both", expand=True)
        self.back_callback = back_callback

        self.btn_back = ctk.CTkButton(self, text="←", width=40, command=self.back_callback, font=("Times New Roman", 16))
        self.btn_back.place(x=10, y=10)

        # Output container with refresh button and output frame
        self.output_container = ctk.CTkFrame(self, fg_color="transparent")
        self.output_container.pack(pady=(100, 5), fill="x", padx=10)

        # Output frame styled like GCD: white background, blue border
        self.output_frame = ctk.CTkFrame(self.output_container, fg_color="white", border_width=2, border_color="#3B82F6")
        self.output_frame.pack(side="left", fill="x", expand=True)

        # Result label centered inside the output frame
        self.result_label = ctk.CTkLabel(self.output_frame, text="", font=RESULT_FONT, text_color="darkblue")
        self.result_label.pack(padx=10, pady=10, anchor="center")

        # Refresh button beside output frame
        self.btn_refresh = ctk.CTkButton(self.output_container, text="⟲", width=40, command=self.refresh_all, font=("Times New Roman", 16))
        self.btn_refresh.pack(side="left", padx=5, pady=10)

        # Frame for Calc Mode and Method side by side
        top_options_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_options_frame.pack(pady=(10, 20), padx=20, fill="x")

        # Calculation Mode
        calc_mode_frame = ctk.CTkFrame(top_options_frame, fg_color="transparent")
        calc_mode_frame.pack(side="left", expand=True, fill="x", padx=(0, 10))
        self.label_calc_mode = ctk.CTkLabel(calc_mode_frame, text="Calculation Mode:", font=FONT)
        self.label_calc_mode.pack(anchor="w")
        self.calc_mode = ctk.CTkOptionMenu(calc_mode_frame, values=["Capacitance", "Capacity"], font=FONT)
        self.calc_mode.set("Capacitance")
        self.calc_mode.pack(fill="x")

        # Method
        method_frame = ctk.CTkFrame(top_options_frame, fg_color="transparent")
        method_frame.pack(side="left", expand=True, fill="x", padx=(10, 0))
        self.label_method = ctk.CTkLabel(method_frame, text="Method:", font=FONT)
        self.label_method.pack(anchor="w")
        self.method = ctk.CTkOptionMenu(method_frame, values=["Gravimetric", "Areal", "Volumetric"], command=self.update_input_fields, font=FONT)
        self.method.set("Gravimetric")
        self.method.pack(fill="x")

        # Scan Rate
        self.label_scan_rate = ctk.CTkLabel(self, text="Scan Rate:", font=FONT)
        self.label_scan_rate.pack(anchor="w", padx=10)
        scan_rate_frame = ctk.CTkFrame(self, fg_color="transparent")
        scan_rate_frame.pack(fill="x", padx=10)
        self.entry_scan_rate = ctk.CTkEntry(scan_rate_frame, font=FONT)
        self.entry_scan_rate.pack(side="left", fill="x", expand=True)
        self.scan_rate_unit = ctk.CTkOptionMenu(scan_rate_frame, values=["mV/s", "V/s"], font=FONT)
        self.scan_rate_unit.set("mV/s")
        self.scan_rate_unit.pack(side="left", padx=10)

        # Dynamic Parameter Input (mass, area or volume)
        self.label_param = ctk.CTkLabel(self, text="Active material mass:", font=FONT)
        self.label_param.pack(anchor="w", padx=10)
        self.param_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.param_frame.pack(fill="x", padx=10)
        self.entry_param = ctk.CTkEntry(self.param_frame, font=FONT)
        self.entry_param.pack(side="left", fill="x", expand=True)
        self.param_unit = ctk.CTkOptionMenu(self.param_frame, values=["g", "mg"], font=FONT)
        self.param_unit.set("mg")
        self.param_unit.pack(side="left", padx=10)

        # Filepath
        self.label_filepath = ctk.CTkLabel(self, text="CSV file path:", font=FONT)
        self.label_filepath.pack(anchor="w", padx=10)
        self.filepath_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.filepath_frame.pack(fill="x", padx=10)
        self.entry_filepath = ctk.CTkEntry(self.filepath_frame, font=FONT)
        self.entry_filepath.pack(side="left", fill="x", expand=True)
        self.btn_browse = ctk.CTkButton(self.filepath_frame, text="Browse", width=140, command=self.browse_file, font=FONT)
        self.btn_browse.pack(side="left", padx=10)

        # Integral output label (moved just above the AUC button)
        self.auc_integral_label = ctk.CTkLabel(self, text="", font=FONT, text_color="darkgreen")
        self.auc_integral_label.pack(pady=(10, 5))

        # AUC display section button
        self.auc_button = ctk.CTkButton(self, text="View AUC & Integral", command=self.show_auc_integral, font=FONT, width=350)
        self.auc_button.pack(pady=(5, 10))

        # Calculate Button (width and position similar to GCD Frame)
        self.calc_button = ctk.CTkButton(self, text="Calculate", command=self.calculate, font=FONT1, width=350, height=50)
        self.calc_button.pack(pady=(5, 30))

        self.update_input_fields("Gravimetric")

    def update_input_fields(self, method):
        if method == "Gravimetric":
            self.label_param.configure(text="Active material mass:")
            self.param_unit.configure(values=["g", "mg"])
            self.param_unit.set("mg")
            self.param_unit.configure(state="normal")
        elif method == "Areal":
            self.label_param.configure(text="Active material area:")
            self.param_unit.configure(values=["cm²"])
            self.param_unit.set("cm²")
            self.param_unit.configure(state="disabled")
        elif method == "Volumetric":
            self.label_param.configure(text="Active material volume:")
            self.param_unit.configure(values=["cm³"])
            self.param_unit.set("cm³")
            self.param_unit.configure(state="disabled")

    def refresh_all(self):
         # Reset all fields to default
        self.calc_mode.set("Capacitance")
        self.method.set("Gravimetric")
        self.update_input_fields("Gravimetric")

        self.entry_scan_rate.delete(0, ctk.END)
        self.entry_scan_rate.insert(0, "")

        self.entry_param.delete(0, ctk.END)
        self.entry_param.insert(0, "")

        self.entry_filepath.delete(0, ctk.END)
        self.result_label.configure(text="")
        self.auc_integral_label.configure(text="")


    def browse_file(self):
        filename = filedialog.askopenfilename(title="Select CSV file", filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if filename:
            self.entry_filepath.delete(0, ctk.END)
            self.entry_filepath.insert(0, filename)

    def calculate(self):
        try:
            filepath = self.entry_filepath.get()
            if not filepath:
                raise ValueError("Please select a CSV file.")

            method = self.method.get()
            scan_rate = float(self.entry_scan_rate.get())
            if self.scan_rate_unit.get() == "mV/s":
                scan_rate /= 1000

            voltage, current = read_cv_csv(filepath)

            # Get user input parameter
            value = float(self.entry_param.get())
            if method == "Gravimetric" and self.param_unit.get() == "mg":
                value /= 1000

            calc_mode = self.calc_mode.get()
            result = None

            if calc_mode == "Capacitance":
                if method == "Gravimetric":
                    result = cv_specific_capacitance_gravimetric(voltage, current, scan_rate, value)
                    self.result_label.configure(text=f"Gravimetric Specific Capacitance: {result:.2f} F/g")
                elif method == "Areal":
                    result = cv_specific_capacitance_areal(voltage, current, scan_rate, value)
                    self.result_label.configure(text=f"Areal Specific Capacitance: {result:.2f} F/cm²")
                elif method == "Volumetric":
                    result = cv_specific_capacitance_volumetric(voltage, current, scan_rate, value)
                    self.result_label.configure(text=f"Volumetric Specific Capacitance: {result:.2f} F/cm³")

            elif calc_mode == "Capacity":
                if method == "Gravimetric":
                    result = cv_specific_capacity_gravimetric(voltage, current, scan_rate, value)
                    self.result_label.configure(text=f"Gravimetric Specific Capacity: {result:.2f} C/g")
                elif method == "Areal":
                    result = cv_specific_capacity_areal(voltage, current, scan_rate, value)
                    self.result_label.configure(text=f"Areal Specific Capacity: {result:.2f} C/cm²")
                elif method == "Volumetric":
                    result = cv_specific_capacity_volumetric(voltage, current, scan_rate, value)
                    self.result_label.configure(text=f"Volumetric Specific Capacity: {result:.2f} C/cm³")

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def plot_auc(self):
        try:
            filepath = self.entry_filepath.get()
            if not filepath:
                raise ValueError("Please select a CSV file.")

            scan_rate = float(self.entry_scan_rate.get())
            if self.scan_rate_unit.get() == "mV/s":
                scan_rate /= 1000

            voltage, current = read_cv_csv(filepath)
            auc = np.trapz(current, voltage)

            plt.figure(figsize=(6, 4))
            plt.plot(voltage, current, label="CV Curve")
            plt.fill_between(voltage, current, alpha=0.3, label=f"AUC = {auc:.2e} (V·A)")
            plt.xlabel("Voltage (V)")
            plt.ylabel("Current (A)")
            plt.title("CV Curve and Area Under Curve")
            plt.legend()
            plt.grid(True)
            plt.tight_layout()
            plt.show()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_auc_integral(self):
        try:
            filepath = self.entry_filepath.get()
            if not filepath:
                raise ValueError("Please select a CSV file.")

            voltage, current = read_cv_csv(filepath)
            voltage = np.array(voltage)
            current = np.array(current)

            # Compute AUC (Current vs Voltage)
            auc = np.trapezoid(current, voltage)

            # Compute integral (Current vs Time)
            scan_rate = float(self.entry_scan_rate.get())
            if self.scan_rate_unit.get() == "mV/s":
                scan_rate /= 1000  # convert to V/s
            time_array = (voltage - voltage.min()) / scan_rate
            integral_value = np.trapezoid(current, time_array)

            
            # Label to display AUC and Integral values
            # Don't create new button or label here — just update existing label
            self.auc_integral_label.configure(
                text=f"AUC: {auc:.4f} A·V | Integral: {integral_value:.4f} A·s"
            )

            # Plot Current vs Voltage with shaded AUC
            plt.figure(figsize=(8,5))
            plt.plot(voltage, current, label='CV curve (I vs V)', color='blue')
            plt.fill_between(voltage, 0, current, color='cyan', alpha=0.3, label='Area under curve (AUC)')
            plt.xlabel("Voltage (V)")
            plt.ylabel("Current (A)")
            plt.title("Cyclic Voltammetry Curve with AUC")
            plt.legend()
            plt.grid(True)
            plt.tight_layout()
            plt.show()

        except Exception as e:
            messagebox.showerror("Error", str(e))
class LSVFrame(ctk.CTkFrame):
    def __init__(self, master, go_home_callback):
        super().__init__(master)
        self.go_home_callback = go_home_callback
        self.converted_df = None  # To store converted data after reference conversion
        self.init_ui()

    def init_ui(self):

         # === Top Bar with Back Button ===
        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.pack(fill="x", padx=20, pady=(10, 10))

        # === Title (New Line) ===
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(fill="x", padx=20, pady=(10, 0))

        ctk.CTkLabel(title_frame, text="Reference Converter",
                    font=("Times New Roman", 26, "bold"),
                    text_color="darkgreen").pack(anchor="w")  # align left, or use .pack(anchor="center") to center


        ctk.CTkButton(top_bar, text="←", width=50, font=("Times New Roman", 20),
                    command=self.go_home_callback).pack(side="left")


        # === File Upload Section ===
        file_frame = ctk.CTkFrame(self, fg_color="transparent")
        file_frame.pack(fill="x", padx=20, pady=10)

        self.file_path = ctk.StringVar()
        self.file_entry = ctk.CTkEntry(file_frame, textvariable=self.file_path,
                                       placeholder_text="Select CSV File", state="disabled",
                                       font=("Times New Roman", 18), width=350)
        self.file_entry.pack(side="left", padx=(0, 10), fill="x", expand=True)

        self.browse_button = ctk.CTkButton(file_frame, text="Browse", font=("Times New Roman", 16),
                                           width=120, command=self.browse_file)
        self.browse_button.pack(side="left")

        # === Reference Selection ===
        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(fill="x", padx=20, pady=(0, 10))

        self.measured_ref = ctk.CTkOptionMenu(input_frame,
                                              values=["Ag/AgCl (3M KCl)", "Ag/AgCl (Sat. KCl)", "SCE", "Hg/HgO"],
                                              font=("Times New Roman", 18), width=220)
        self.measured_ref.set("Ag/AgCl (3M KCl)")
        self.measured_ref.pack(side="left", padx=(0, 10))

        self.pH_entry = ctk.CTkEntry(input_frame, placeholder_text="pH", width=100,
                                     font=("Times New Roman", 18))
        self.pH_entry.pack(side="left", padx=(0, 10))

        self.desired_ref = ctk.CTkOptionMenu(input_frame, values=["RHE", "SHE"],
                                             font=("Times New Roman", 18), width=150)
        self.desired_ref.set("RHE")
        self.desired_ref.pack(side="left")

        # === Conversion Buttons (Convert + Copy) Center Aligned ===

        self.output_label = ctk.CTkLabel(self, text="", font=("Times New Roman", 18), text_color="darkblue")
        self.output_label.pack(pady=(0, 10))

        
        button_frame = ctk.CTkFrame(self, fg_color="transparent")
        button_frame.pack(pady=(0, 10), padx=20)

        convert_btn = ctk.CTkButton(button_frame, text="Convert",
                                    font=("Times New Roman", 18),
                                    width=180, height=45,
                                    command=self.convert_only)
        convert_btn.pack(side="left", padx=10)

        copy_btn = ctk.CTkButton(button_frame, text="📋",  # or use "Copy"
                                font=("Times New Roman", 18),
                                width=60, height=45,
                                command=self.copy_to_clipboard)
        copy_btn.pack(side="left", padx=10)


        # === Divider ===
        ctk.CTkFrame(self, height=2, fg_color="lightgray").pack(fill="x", padx=20, pady=10)

        # === Overpotential Section ===
        ctk.CTkLabel(self, text="Overpotential Calculator",
                     font=("Times New Roman", 26, "bold"), text_color="darkgreen").pack(padx=20, anchor="w")

        self.use_rhe_var = tk.BooleanVar(value=False)
        self.use_rhe_checkbox = ctk.CTkCheckBox(self,
                                                text="Data already in RHE scale (Paste below)",
                                                font=("Times New Roman", 16),
                                                variable=self.use_rhe_var,
                                                command=self.toggle_rhe_entry)
        self.use_rhe_checkbox.pack(padx=20, anchor="w", pady=(10, 5))

        # Scrollable Textbox with Scrollbars
        text_frame = tk.Frame(self)
        text_frame.pack(fill="x", padx=20, pady=(0, 10))

        self.rhe_textbox = tk.Text(text_frame, height=3, wrap=tk.NONE, font=("Times New Roman", 14))
        self.rhe_textbox.configure(state="disabled")
        self.rhe_textbox.pack(side="left", fill="x", expand=True)

        y_scroll = tk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.rhe_textbox.yview)
        y_scroll.pack(side="right", fill="y")
        self.rhe_textbox.configure(yscrollcommand=y_scroll.set)

        x_scroll = tk.Scrollbar(self, orient=tk.HORIZONTAL, command=self.rhe_textbox.xview)
        x_scroll.pack(fill="x", padx=20)
        self.rhe_textbox.configure(xscrollcommand=x_scroll.set)

        # === Dropdowns and Custom Inputs ===
        overpot_input_frame = ctk.CTkFrame(self, fg_color="transparent")
        overpot_input_frame.pack(fill="x", padx=20, pady=(0, 10))

        # Frame for Current dropdown + custom entry
        current_frame = ctk.CTkFrame(overpot_input_frame, fg_color="transparent")
        current_frame.pack(side="left", padx=(0, 20))

        # Horizontal frame for label + dropdown
        current_label_dropdown_frame = ctk.CTkFrame(current_frame, fg_color="transparent")
        current_label_dropdown_frame.pack(fill="x")

        ctk.CTkLabel(current_label_dropdown_frame, text="Current:",
                    font=("Times New Roman", 18, "bold")).pack(side="left", pady=2)

        self.desired_current_dropdown = ctk.CTkOptionMenu(current_label_dropdown_frame,
                                                        values=["10", "50", "100", "Custom"],
                                                        font=("Times New Roman", 18),
                                                        command=self.toggle_custom_current,
                                                        width=100)
        self.desired_current_dropdown.set("10")
        self.desired_current_dropdown.pack(side="right", padx=(10, 0))

        # Custom entry below the dropdown, initially hidden
        self.custom_current_entry = ctk.CTkEntry(current_frame, width=100,  # width matches dropdown
                                                placeholder_text="Current mA",
                                                font=("Times New Roman", 12),
                                                state="disabled")
        # Don't pack now, it will be packed only on toggle_custom_current when needed
        # self.custom_current_entry.pack(pady=(35,0))  # DON'T pack here initially


        threshold_frame = ctk.CTkFrame(overpot_input_frame, fg_color="transparent")
        threshold_frame.pack(side="right", padx=(0, 20))

        threshold_label_dropdown_frame = ctk.CTkFrame(threshold_frame, fg_color="transparent")
        threshold_label_dropdown_frame.pack(fill="x")

        ctk.CTkLabel(threshold_label_dropdown_frame, text="Thermodynamic Threshold:",
                    font=("Times New Roman", 18, "bold")).pack(side="left", pady=2)

        self.thermo_type_dropdown = ctk.CTkOptionMenu(threshold_label_dropdown_frame,
                                                    values=["HER", "OER", "Custom"],
                                                    font=("Times New Roman", 18),
                                                    command=self.toggle_custom_thermo,
                                                    width=100)
        self.thermo_type_dropdown.set("HER")
        self.thermo_type_dropdown.pack(side="right", padx=(10, 0))

        self.custom_thermo_entry = ctk.CTkEntry(threshold_frame, width=100,  # match width
                                                placeholder_text="Potential (V)",
                                                font=("Times New Roman", 12),
                                                state="disabled")
        # Don't pack initially


        # Calculate button
        self.calc_button = ctk.CTkButton(self, text="Calculate Overpotential",
                                        font=("Times New Roman", 18, "bold"),
                                        height=50,
                                        command=self.calculate_overpotential,
                                        state="disabled")
        self.calc_button.pack(padx=20, pady=(10, 5), fill="x")


        # === Output on One Line ===
        result_frame = ctk.CTkFrame(self, fg_color="transparent")
        result_frame.pack(padx=20, pady=(5, 0), fill="x")

        self.result_overpotential_label = ctk.CTkLabel(result_frame, text="", font=("Times New Roman", 22, "bold"),
                                                       text_color="darkgreen")
        self.result_overpotential_label.pack(anchor="center", pady=(15, 0))

    def browse_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if file_path:
            self.file_path.set(file_path)
            self.calc_button.configure(state="disabled")
            self.output_label.configure(text="")
            self.converted_df = None

    def toggle_rhe_entry(self):
        if self.use_rhe_var.get():
            self.rhe_textbox.configure(state="normal")
            self.calc_button.configure(state="normal")
            self.browse_button.configure(state="disabled")
            self.measured_ref.configure(state="disabled")
            self.pH_entry.configure(state="disabled")
            self.desired_ref.configure(state="disabled")
        else:
            self.rhe_textbox.delete("1.0", "end")
            self.rhe_textbox.configure(state="disabled")
            self.calc_button.configure(state="disabled")
            self.browse_button.configure(state="normal")
            self.measured_ref.configure(state="normal")
            self.pH_entry.configure(state="normal")
            self.desired_ref.configure(state="normal")

    def toggle_custom_current(self, value):
        if value == "Custom":
            self.custom_current_entry.configure(state="normal")
        else:
            self.custom_current_entry.delete(0, "end")
            self.custom_current_entry.configure(state="disabled")

    def toggle_custom_thermo(self, value):
        if value == "Custom":
            self.custom_thermo_entry.configure(state="normal")
        else:
            self.custom_thermo_entry.delete(0, "end")
            self.custom_thermo_entry.configure(state="disabled")

    def convert_only(self):
        file_path = self.file_path.get()
        if not file_path:
            messagebox.showerror("Error", "Please select a CSV file.")
            return

        try:
            df = pd.read_csv(file_path, header=None)
            df.columns = ["Potential", "Current"]
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read CSV: {e}")
            return

        measured_ref_val = self.measured_ref.get()
        desired_ref_val = self.desired_ref.get()
        pH_text = self.pH_entry.get()

        try:
            pH = float(pH_text)
        except ValueError:
            messagebox.showerror("Error", "Invalid pH value. Please enter a valid number.")
            return

        try:
            self.converted_df = convert_reference_potential(df, measured_ref_val, desired_ref_val, pH)
            self.output_label.configure(text="Conversion successful. Ready to copy.")
            self.calc_button.configure(state="normal")
        except Exception as e:
            messagebox.showerror("Error", f"Conversion failed: {e}")
            self.converted_df = None
            self.output_label.configure(text="")


    def copy_to_clipboard(self):
        if self.converted_df is None:
            messagebox.showerror("Error", "No converted data to copy. Please convert first.")
            return

        try:
            self.converted_df[["Corrected Potential", "Current (mA)"]].to_clipboard(index=False)
            self.output_label.configure(text="Corrected potential copied to clipboard.")
        except KeyError:
            messagebox.showerror("Error", "Column 'Corrected Potential' not found.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to copy to clipboard: {e}")



    def calculate_overpotential(self):
        
        # Prepare data for calculation
        if self.use_rhe_var.get():
            # User pasted data already in RHE scale
            raw_text = self.rhe_textbox.get("1.0", "end").strip()
            if not raw_text:
                messagebox.showerror("Error", "Please paste RHE-scaled CSV data.")
                return
            try:
                from io import StringIO
                df = pd.read_csv(StringIO(raw_text))

                # Rename columns if needed
                if list(df.columns) != ["Corrected Potential", "Current (mA)"]:
                    df.columns = ["Corrected Potential", "Current"]

                # Ask user if current is in Amps and convert to mA if yes
                answer = messagebox.askyesno("Current Units",
                                            "Is the current in Amps? (Yes = Amps, No = mA)")
                if answer:
                    df["Current (mA)"] = df["Current"] * 1000
                    df.drop(columns=["Current"], inplace=True)
                else:
                    if "Current (mA)" not in df.columns:
                        df.rename(columns={"Current": "Current (mA)"}, inplace=True)

            except Exception as e:
                messagebox.showerror("Error", f"Failed to read pasted CSV data: {e}")
                return
        else:
            if self.converted_df is None:
                messagebox.showerror("Error", "Please convert the reference potential first.")
                return
            df = self.converted_df

        # Get desired current in mA
        desired_current_str = self.desired_current_dropdown.get()
        if desired_current_str == "Custom":
            current_text = self.custom_current_entry.get()
            try:
                desired_current = float(current_text)
                if desired_current <= 0:
                    raise ValueError("Current must be positive")
            except Exception:
                messagebox.showerror("Error", "Enter a valid positive custom current.")
                return
        else:
            desired_current = float(desired_current_str)

        # Get thermodynamic potential
        thermo_type = self.thermo_type_dropdown.get()
        if thermo_type == "HER":
            thermo_potential = 0.0
        elif thermo_type == "OER":
            thermo_potential = 1.23
        else:
            custom_pot_text = self.custom_thermo_entry.get()
            try:
                thermo_potential = float(custom_pot_text)
            except Exception:
                messagebox.showerror("Error", "Enter a valid custom thermodynamic potential.")
                return

        try:
            result = calculate_overpotential(df, desired_current, thermo_potential)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to calculate overpotential: {e}")
            return

        # Display results
        self.result_overpotential_label.configure(text=f"Overpotential: {result['overpotential']:.3f} mV")


    def toggle_custom_current(self, choice):
        if choice == "Custom":
            self.custom_current_entry.configure(state="normal")
            self.custom_current_entry.pack(pady=(5, 0))
        else:
            self.custom_current_entry.pack_forget()
            self.custom_current_entry.configure(state="disabled")
            self.custom_current_entry.delete(0, "end")

    def toggle_custom_thermo(self, choice):
        if choice == "Custom":
            self.custom_thermo_entry.configure(state="normal")
            self.custom_thermo_entry.pack(pady=(5, 0))
        else:
            self.custom_thermo_entry.pack_forget()
            self.custom_thermo_entry.configure(state="disabled")
            self.custom_thermo_entry.delete(0, "end")
class CdlFrame(ctk.CTkFrame):
    def __init__(self, parent, show_home_callback=None):
        super().__init__(parent)
        self.show_home_callback = show_home_callback
        self.file_paths = []
        self.scanrate_vars = []
        self.filename_labels = []
        self.file_widgets = []
        self.max_visible_files = 5
        self.scan_rates = None
        self.cap_currents = None
        self.cdl_value = None

        # --- UI setup ---
        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.pack(fill="x", padx=20, pady=(10, 5))
        if self.show_home_callback:
            ctk.CTkButton(top_bar, text="←", width=50,
                          font=("Times New Roman", 20),
                          command=self.show_home_callback).pack(side="left")

        ctk.CTkLabel(self, text="Cdl Calculator",
                     font=("Times New Roman", 28, "bold"),
                     text_color="darkgreen").pack(pady=(10, 15))
        ctk.CTkLabel(self, text="Upload CV files",
                     font=("Times New Roman", 18, "bold")).pack(pady=(0, 5))

        self.entries_frame = ctk.CTkScrollableFrame(self, width=520, height=250)
        self.entries_frame.pack(pady=(0, 15), padx=20)
        for i in range(self.max_visible_files):
            self._add_file_row(i)

        btn_row_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_row_frame.pack(pady=(0, 20))
        ctk.CTkButton(btn_row_frame, text="Add More Files", width=160,
                      font=("Times New Roman", 16),
                      command=self.add_more_files).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btn_row_frame, text="Reset", width=100,
                      font=("Times New Roman", 16),
                      command=self.reset_all).pack(side="left")

        middle_frame = ctk.CTkFrame(self)
        middle_frame.pack(pady=(0, 20), padx=20, fill="x")
        ctk.CTkLabel(middle_frame, text="Selected potential (V): ",
                     font=("Times New Roman", 18)).pack(side="left")
        self.middle_potential_var = ctk.StringVar(value="")
        self.middle_potential_entry = ctk.CTkEntry(middle_frame, width=120,
                                                   textvariable=self.middle_potential_var,
                                                   font=("Times New Roman", 18))
        self.middle_potential_entry.pack(side="left")
        self.select_pot_btn = ctk.CTkButton(middle_frame, text="Select from plot", width=140,
                                           font=("Times New Roman", 14),
                                           command=self.select_potential_from_plot)
        self.select_pot_btn.pack(side="left", padx=(10, 0))

        btn_frame = ctk.CTkFrame(self)
        btn_frame.pack(pady=(0, 10))
        ctk.CTkButton(btn_frame, text="Calculate Cdl", width=140,
                      font=("Times New Roman", 16),
                      command=self.calculate_cdl).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Plot Cdl", width=140,
                      font=("Times New Roman", 16),
                      command=self.plot_cdl).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Copy Result", width=140,
                      font=("Times New Roman", 16),
                      command=self.copy_result).pack(side="left", padx=5)

        result_container = ctk.CTkFrame(self, fg_color="white", corner_radius=10)
        result_container.pack(padx=20, pady=20, fill="x")
        self.result_var = ctk.StringVar(value="Cdl = N/A")
        ctk.CTkLabel(result_container, textvariable=self.result_var,
                     font=("Times New Roman", 22, "bold"),
                     text_color="darkgreen").pack(padx=15, pady=15)

    def _add_file_row(self, index):
        frame = ctk.CTkFrame(self.entries_frame, height=50)
        frame.pack(fill="x", pady=4, padx=5)
        ctk.CTkButton(frame, text="Upload File", width=100,
                      font=("Times New Roman", 14),
                      command=lambda idx=index: self.upload_file(idx)).pack(side="left", pady=5)
        filename_label = ctk.CTkLabel(frame, text="No file", anchor="w",
                                      font=("Times New Roman", 14))
        filename_label.pack(side="left", padx=10, fill="x", expand=True, pady=5)
        scanrate_label = ctk.CTkLabel(frame, text="Scan rate (mV/s):",
                                      font=("Times New Roman", 14))
        scanrate_label.pack(side="left", padx=(10, 2), pady=5)
        scanrate_var = ctk.StringVar(value="")
        ctk.CTkEntry(frame, width=80, placeholder_text="mV/s",
                     textvariable=scanrate_var,
                     font=("Times New Roman", 14)).pack(side="left", padx=5, pady=5)
        self.file_widgets.append((None, filename_label, None, None))
        self.filename_labels.append(filename_label)
        self.scanrate_vars.append(scanrate_var)

    def add_more_files(self):
        idx = len(self.file_widgets)
        self._add_file_row(idx)

    def reset_all(self):
        self.file_paths.clear()
        self.scan_rates = None
        self.cap_currents = None
        self.cdl_value = None
        for _, filename_label, _, _ in self.file_widgets:
            filename_label.configure(text="No file")
        self.middle_potential_var.set("")
        self.result_var.set("Cdl = N/A")

    def upload_file(self, idx):
        file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if file_path:
            # Update existing or add new entry
            for i, (upload_idx, _) in enumerate(self.file_paths):
                if upload_idx == idx:
                    self.file_paths[i] = (idx, file_path)
                    break
            else:
                self.file_paths.append((idx, file_path))
            self.filename_labels[idx].configure(text=file_path.split("/")[-1])

    def select_potential_from_plot(self):
        if not self.file_paths:
            messagebox.showwarning("No files", "Please upload CV files first.")
            return
        try:
            file_scanrate_list = []
            for upload_idx, file_path in self.file_paths:
                sr_mV = self.scanrate_vars[upload_idx].get()
                if not sr_mV:
                    raise ValueError(f"Scan rate missing for {file_path.split('/')[-1]}")
                scan_rate_Vs = float(sr_mV) / 1000.0
                file_scanrate_list.append((file_path, scan_rate_Vs * 1000))  # pass mV/s for label
            selected_potential = plot_cv_files(file_scanrate_list)
            if selected_potential is not None:
                self.middle_potential_var.set(f"{selected_potential:.4f}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def calculate_cdl(self):
        try:
            file_scanrate_list = []
            for upload_idx, file_path in self.file_paths:
                sr_mV = self.scanrate_vars[upload_idx].get()
                if not sr_mV:
                    raise ValueError(f"Scan rate missing for {file_path.split('/')[-1]}")
                scan_rate_mv = float(sr_mV)
                file_scanrate_list.append((file_path, scan_rate_mv))
            middle_pot = float(self.middle_potential_var.get())
            self.cdl_value, scan_rates, cap_currents = calculate_cdl(
                file_scanrate_list, middle_pot
            )
            self.scan_rates = scan_rates
            self.cap_currents = cap_currents
            self.result_var.set(f"Cdl = {self.cdl_value:.4f} mF")
        except Exception as e:
            messagebox.showerror("Calculation Error", str(e))

    def plot_cdl(self):
        if self.cdl_value is None:
            messagebox.showwarning("No Data", "Please calculate Cdl first.")
            return
        try:
            plot_cdl(self.scan_rates, self.cap_currents, self.cdl_value)
        except Exception as e:
            messagebox.showerror("Plot Error", str(e))

    def copy_result(self):
        if self.cdl_value is None:
            messagebox.showwarning("No Data", "No result to copy.")
            return
        try:
            lines = ["Scan Rate (V/s)\tCapacitive Current (mA)"]
            for x, y in zip(self.scan_rates, self.cap_currents):
                lines.append(f"{x:.6f}\t{y:.6f}")
            clipboard.copy("\n".join(lines))
            messagebox.showinfo("Copied", "Result copied to clipboard.")
        except Exception as e:
            messagebox.showerror("Copy Error", f"Failed to copy data: {e}")

class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("EChemAnalyser")
        self.geometry("550x650")
        self.resizable(False, False)

        self.home_screen = HomeScreen(self, self.show_gcd_frame, self.show_cv_frame, self.show_lsv_frame, self.show_cdl_frame)
        self.gcd_frame = GCDFrame(self, self.show_home_screen)
        self.cv_frame = CVFrame(self, self.show_home_screen)
        self.lsv_frame = LSVFrame(self, self.show_home_screen)
        self.cdl_frame = CdlFrame(self, self.show_home_screen)

        self.gcd_frame.pack_forget()
        self.cv_frame.pack_forget()
        self.lsv_frame.pack_forget()
        self.cdl_frame.pack_forget()

    def show_home_screen(self):
        self.gcd_frame.pack_forget()
        self.cv_frame.pack_forget()
        self.lsv_frame.pack_forget()
        self.cdl_frame.pack_forget()
        self.home_screen.pack(fill="both", expand=True)

    def show_gcd_frame(self):
        self.home_screen.pack_forget()
        self.cv_frame.pack_forget()
        self.lsv_frame.pack_forget()
        self.cdl_frame.pack_forget()
        self.gcd_frame.pack(fill="both", expand=True)

    def show_cv_frame(self):
        self.home_screen.pack_forget()
        self.gcd_frame.pack_forget()
        self.lsv_frame.pack_forget()
        self.cdl_frame.pack_forget()
        self.cv_frame.pack(fill="both", expand=True)

    def show_lsv_frame(self):
        self.home_screen.pack_forget()
        self.gcd_frame.pack_forget()
        self.cv_frame.pack_forget()
        self.cdl_frame.pack_forget()
        self.lsv_frame.pack(fill="both", expand=True)

    def show_cdl_frame(self):
        self.home_screen.pack_forget()
        self.gcd_frame.pack_forget()
        self.cv_frame.pack_forget()
        self.lsv_frame.pack_forget()
        self.cdl_frame.pack(fill="both", expand=True)

if __name__ == "__main__":
    app = MainApp()
    app.mainloop()

