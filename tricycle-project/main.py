import csv
import os
import re
from datetime import datetime

RESET = "\033[0m"
CYAN = "\033[96m"
BLUE = "\033[94m"
WHITE = "\033[97m"
BOLD = "\033[1m"

DATA_FILE = "data/records.csv"
LOG_FILE = "data/activity_log.txt"


# Load trip records
def load_trips():
    trips = []

    try:
        with open(DATA_FILE, "r", newline="") as file:
            reader = csv.DictReader(file)

            required_fields = ["trip_id", "date", "passenger_count", "total_money"]

            if reader.fieldnames is None:
                raise ValueError("CSV file has no header.")

            if not all(field in reader.fieldnames for field in required_fields):
                raise ValueError("CSV file has incorrect columns.")

            for row in reader:
                row["passenger_count"] = int(row["passenger_count"])
                row["total_money"] = float(row["total_money"])
                trips.append(row)

        return trips, True

    except FileNotFoundError:
        print("No records file found. Starting with an empty list.")
        return trips, True

    except (ValueError, KeyError, csv.Error, OSError):
        print("Warning: Records file is damaged or contains invalid data.")
        return trips, False


# Save trip records
def save_trips(trips):
    os.makedirs("data", exist_ok=True)

    with open(DATA_FILE, "w", newline="") as file:
        fieldnames = ["trip_id", "date", "passenger_count", "total_money"]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(trips)


# Activity log
def log_activity(action):
    os.makedirs("data", exist_ok=True)

    with open(LOG_FILE, "a") as file:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        file.write(f"[{timestamp}] {action}\n")


# Input validation
def get_valid_trip_id():
    while True:
        trip_id = input("Enter Trip ID (TRP-001) or 0 to cancel: ").strip().upper()

        if trip_id == "0":
            return None

        if re.fullmatch(r"TRP-\d{3}", trip_id):
            return trip_id

        print("Invalid ID. Use the format TRP-001.")


def get_valid_date():
    while True:
        date = input("Enter date (YYYY-MM-DD) or 0 to cancel: ").strip()

        if date == "0":
            return None

        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
                raise ValueError

            datetime.strptime(date, "%Y-%m-%d")
            return date

        except ValueError:
            print("Invalid date. Example: 2026-11-30.")


def get_valid_passengers():
    while True:
        value = input("Enter passenger count or 0 to cancel: ").strip()

        if value == "0":
            return None

        try:
            count = int(value)

            if count >= 1:
                return count

            print("Passenger count must be at least 1.")

        except ValueError:
            print("Please enter a valid whole number.")


def get_valid_money():
    while True:
        value = input("Enter total money or 0 to cancel: ").strip()

        if value == "0":
            return None

        try:
            money = float(value)

            if money > 0:
                return money

            print("Money must be greater than 0.")

        except ValueError:
            print("Please enter a valid amount.")


# Find a trip without displaying it
def find_trip(trips, trip_id):
    for trip in trips:
        if trip["trip_id"] == trip_id:
            return trip

    return None


# Add trip
def add_trip(trips):
    print("\n--- ADD NEW TRIP ---")
    print("Type 0 anytime to cancel and return to the main menu.")

    trip_id = get_valid_trip_id()

    if trip_id is None:
        print("Adding trip cancelled.")
        return

    if find_trip(trips, trip_id):
        print("Trip ID already exists.")
        return

    date = get_valid_date()

    if date is None:
        print("Adding trip cancelled.")
        return

    passenger_count = get_valid_passengers()

    if passenger_count is None:
        print("Adding trip cancelled.")
        return

    total_money = get_valid_money()

    if total_money is None:
        print("Adding trip cancelled.")
        return

    new_trip = {
        "trip_id": trip_id,
        "date": date,
        "passenger_count": passenger_count,
        "total_money": total_money,
    }

    trips.append(new_trip)
    save_trips(trips)
    log_activity(f"Added trip: {trip_id}")

    print("Trip added successfully!")


# View all trips
def view_trips(trips):
    print("\n--- ALL TRIP RECORDS ---")

    if not trips:
        print("No trip records found.")
        return

    for trip in trips:
        print("----------------------------")
        print("Trip ID:", trip["trip_id"])
        print("Date:", trip["date"])
        print("Passengers:", trip["passenger_count"])
        print("Total Money: ₱", f"{trip['total_money']:.2f}")

    log_activity("Viewed all trip records")


# Search trip
def search_trip(trips):
    print("\n--- SEARCH TRIP ---")

    trip_id = input("Enter Trip ID to search: ").strip().upper()
    trip = find_trip(trips, trip_id)

    if trip is None:
        print("Trip not found.")
    else:
        print("\n--- TRIP FOUND ---")
        print("Trip ID:", trip["trip_id"])
        print("Date:", trip["date"])
        print("Passengers:", trip["passenger_count"])
        print("Total Money: ₱", f"{trip['total_money']:.2f}")

    log_activity(f"Searched for trip: {trip_id}")


# Update trip
def update_trip(trips):
    print("\n--- UPDATE TRIP ---")

    trip_id = input("Enter Trip ID to update: ").strip().upper()
    trip = find_trip(trips, trip_id)

    if trip is None:
        print("Trip not found.")
        return

    print("\nCurrent trip information:")
    print("Date:", trip["date"])
    print("Passengers:", trip["passenger_count"])
    print("Total Money: ₱", f"{trip['total_money']:.2f}")

    print("\nEnter the new information.")
    print("Type 0 anytime to cancel.")

    new_date = get_valid_date()

    if new_date is None:
        print("Update cancelled.")
        return

    new_passengers = get_valid_passengers()

    if new_passengers is None:
        print("Update cancelled.")
        return

    new_money = get_valid_money()

    if new_money is None:
        print("Update cancelled.")
        return

    trip["date"] = new_date
    trip["passenger_count"] = new_passengers
    trip["total_money"] = new_money

    save_trips(trips)
    log_activity(f"Trip updated: {trip_id}")

    print("\nTrip updated successfully!")


# Delete trip
def delete_trip(trips):
    print("\n--- DELETE TRIP ---")

    trip_id = input("Enter Trip ID to delete: ").strip().upper()
    trip = find_trip(trips, trip_id)

    if trip is None:
        print("Trip not found.")
        return

    print("\nTrip found:", trip_id)

    confirm = input("Are you sure? (yes/no): ").strip().lower()

    if confirm == "yes":
        trips.remove(trip)
        save_trips(trips)
        log_activity(f"Trip deleted: {trip_id}")
        print("Trip deleted successfully!")
    else:
        print("Deletion cancelled.")


# Earnings summary
def show_earnings_summary(trips):
    print("\n--- EARNINGS SUMMARY ---")

    if not trips:
        print("No trip records available.")
        return

    total_earnings = 0
    total_passengers = 0

    for trip in trips:
        total_earnings += trip["total_money"]
        total_passengers += trip["passenger_count"]

    print("Total Trips:", len(trips))
    print("Total Passengers:", total_passengers)
    print("Total Earnings: ₱", f"{total_earnings:.2f}")

    log_activity("Viewed earnings summary")


# Clear terminal screen
def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


# Feature screen navigation
def screen_navigation():
    print("\n----------------------------")
    print("1. Return to Main Menu")
    print("2. Exit Program")

    while True:
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            return False

        elif choice == "2":
            return True

        else:
            print("Invalid choice. Please select 1 or 2.")


# Main menu
def display_menu():
    print(CYAN + BOLD + "=" * 45 + RESET)
    print(BLUE + BOLD + "          TRICYCLE EARNINGS LOG" + RESET)
    print(CYAN + "       DAILY TRIPS & MONEY TRACKER" + RESET)
    print(CYAN + BOLD + "=" * 45 + RESET)

    print(WHITE + "       [1] Add Trip" + RESET)
    print(WHITE + "       [2] View All Trips" + RESET)
    print(WHITE + "       [3] Search Trip" + RESET)
    print(WHITE + "       [4] Update Trip" + RESET)
    print(WHITE + "       [5] Delete Trip" + RESET)
    print(WHITE + "       [6] Earnings Summary" + RESET)
    print(WHITE + "       [7] Save and Exit" + RESET)

    print(CYAN + "=" * 45 + RESET)


# Main program
def main():
    trips, data_ok = load_trips()

    if not data_ok:
        print("Program stopped to protect your damaged records.")
        return

    log_activity("START")

    while True:
        display_menu()
        choice = input("\nEnter your choice (1-7): ").strip()

        exit_requested = False

        if choice == "1":
            clear_screen()
            add_trip(trips)
            exit_requested = screen_navigation()

        elif choice == "2":
            clear_screen()
            view_trips(trips)
            exit_requested = screen_navigation()

        elif choice == "3":
            clear_screen()
            search_trip(trips)
            exit_requested = screen_navigation()

        elif choice == "4":
            clear_screen()
            update_trip(trips)
            exit_requested = screen_navigation()

        elif choice == "5":
            clear_screen()
            delete_trip(trips)
            exit_requested = screen_navigation()

        elif choice == "6":
            clear_screen()
            show_earnings_summary(trips)
            exit_requested = screen_navigation()

        elif choice == "7":
            exit_requested = True

        else:
            print("Invalid choice. Please select 1-7.")

        if exit_requested:
            save_trips(trips)
            log_activity("EXIT")
            print("\nThank you for using the program!")
            print("Ingat sa biyahe!")
            break


if __name__ == "__main__":
    main()
