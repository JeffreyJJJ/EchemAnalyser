from gcd_manual import process_manual_input as process_gcd_manual
from gcd_csv import process_csv_input as process_gcd_csv
from cv_csv import process_csv_input as process_cv_csv
from lsv import convert_reference_potential, calculate_overpotential  # or your lsv main process function
from cdl import calculate_cdl, plot_cdl  # if you have a main function, else import what you need

def display_menu():
    print("\n=== SuperCap Analyzer ===")
    print("1. GCD - Manual Mode")
    print("2. GCD - Auto Mode (CSV)")
    print("3. CV  - Auto Mode (CSV)")
    print("4. LSV - Auto Mode (CSV)")
    print("5. CDL - Auto Mode (CSV)")
    print("0. Exit")

def main():
    while True:
        display_menu()
        choice = input("Select an option (0–5): ").strip()

        if choice == "1":
            print("\n[ GCD Manual Mode Selected ]")
            process_gcd_manual()
            input("\nPress Enter to return to the main menu...")
        elif choice == "2":
            print("\n[ GCD Auto Mode (CSV) Selected ]")
            process_gcd_csv()
            input("\nPress Enter to return to the main menu...")
        elif choice == "3":
            print("\n[ CV Auto Mode (CSV) Selected ]")
            process_cv_csv()
            input("\nPress Enter to return to the main menu...")
        elif choice == "4":
            print("\n[ LSV Auto Mode (CSV) Selected ]")
            # You may want to implement a lsv main process function and call it here
            # For example:
            # process_lsv_csv()
            print("LSV processing is under construction or add your process function here.")
            input("\nPress Enter to return to the main menu...")
        elif choice == "5":
            print("\n[ CDL Auto Mode (CSV) Selected ]")
            # Similarly, implement your cdl main process function or a wrapper and call here
            print("CDL processing is under construction or add your process function here.")
            input("\nPress Enter to return to the main menu...")
        elif choice == "0":
            print("Exiting SuperCap Analyzer. Goodbye!")
            break
        else:
            print("Invalid selection. Please choose 0–5.")

if __name__ == "__main__":
    main()
