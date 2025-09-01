import json, os, uuid, hashlib, datetime
from services_app import shipping
# import shipping


file_name = 'db_files/drivers.json'
def load_drivers():
    """Loads user data from a JSON file."""
    try:
        with open(file_name, "r") as f:
            users_data = json.load(f)
            return users_data
        return []
    except json.JSONDecodeError:
        return []

driver_data = load_drivers()

# Create new driver
def create_driver(first_name, last_name, user_name, email, phone_number, password, vehicle_id, vehicle_plates, vehicle_name_model):
    """Creates a new driver with initial stats."""
    # Check if the username already exists
    users = load_drivers()
    for data in users:
        if data.get('user_name') == user_name:
            print('Username already taken. Please choose a different username.')
            return

    # If username is available, create the driver
    driver_id = generate_driver_id()
    date = datetime.datetime.now()
    new_driver = {
        "driver_id": driver_id,
        "first_name": first_name,
        "last_name": last_name,
        "user_name": user_name,
        "email": email,
        "phone": phone_number,
        "password": hashpassword(password),
        "current_data_time": date.strftime("%c"),
        "vehicle_id": vehicle_id,
        "vehicle_plates": vehicle_plates,
        "vehicle_name_model": vehicle_name_model,
        "status": "Active",
        # Driver stats
        "stats": {
            "pending_deliveries": 0,
            "deliveries_completed": 0,
            "average_delivery_time": 0,
            "average_rating": 4.5
        },
        "deliveries": []
    }
    # Save the new driver details to the file
    save_details_to_database(new_driver)

    print(f'Driver created successfully with username: {user_name}')
    return driver_id, email


def hashpassword(password):
    """Hashes a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


# Generate unique driver ID
def generate_driver_id():
    """Generates a unique driver ID."""
    return str(uuid.uuid1())


# Save driver details to the database (drivers.json)
def save_details_to_database(driver_details):
    """Saves driver details to the JSON file."""
    file_name = 'db_files/drivers.json'

    # Load existing data from the file
    data = load_drivers()

    # Append the new driver details to the data list
    data.append(driver_details)

    # Write the updated data back to the file
    with open(file_name, 'w') as json_file:
        json.dump(data, json_file, indent=4)

    print('Driver details saved successfully')


def update_driver_stats(driver_id, updates):
    """
    Updates the driver's statistics based on their ID.

    Args:
        driver_id (str): The unique ID of the driver.
        updates (dict): A dictionary containing the fields to update and their new values.
    """
    # Load the existing driver data
    drivers = load_drivers()
    
    for index, driver in enumerate(drivers):
        if driver.get("driver_id") == driver_id:
            # Access the current stats dictionary
            current_stats = driver.get("stats", {})
            
            for key, value in updates.items():
                # Check if the stat exists and is numeric
                if key in current_stats:
                    if isinstance(value, int) and isinstance(current_stats[key], int):
                        current_stats[key] += value  # Increment numeric stats
                    else:
                        current_stats[key] = value  # Overwrite for non-numeric stats
                else:
                    current_stats[key] = value  # Add new stat if it doesn't exist
            
            # Update the driver data with modified stats
            driver["stats"] = current_stats
            
            # Save the updated driver data back to the JSON file
            with open("drivers_data.json", "w") as f:
                json.dump(drivers, f, indent=4)
            
            print(f"Stats for driver ID {driver_id} updated successfully.")
            return  # Exit after updating
    
    print(f"Driver ID {driver_id} not found.")


def get_driver_details_by_id(driver_id):
    drivers_data = load_drivers() 
    for index, data in enumerate(drivers_data):
        if data.get('driver_id') == driver_id:
            print(f"details for {driver_id} retrieved successfully.")
            return drivers_data[index]
        else:
            print(f"driver ID {driver_id} not found.")

def get_driver_details(username, password):
    drivers_data = load_drivers() 
    for data in drivers_data:
        if data.get('user_name') == username and data.get('password') == hashpassword(password):
            return data  # Return the matched record immediately
    # If no match is found after checking all records
    print('Invalid username or password')
    return 'Incorrect username or password'

        
def save_drivers_data(data):
    """Saves user data to a JSON file."""
    with open(file_name, "w") as f:
        json.dump(data, f, indent=4)

def link_shipment_to_driver(driver_id, shipment_id):
    """Links a shipment ID to a driver's profile."""
    drivers = load_drivers()  # Load the list of drivers
    driver_found = False  # Flag to check if driver was found
    
    for index, driver in enumerate(drivers):
        if driver.get("driver_id") == driver_id:
            driver_found = True  # Set the flag if the driver is found
            
            # Ensure 'deliveries' exists as a list
            if "deliveries" not in driver:
                drivers[index]["deliveries"] = []
            
            # Append the shipment ID if it's not already in the list
            if shipment_id not in drivers[index]["deliveries"]:
                drivers[index]["deliveries"].append(shipment_id)
                save_drivers_data(drivers)  # Save the updated drivers data
                print(f"Shipment ID {shipment_id} linked to user {driver_id}.")
            else:
                print(f"Shipment ID {shipment_id} is already linked to user {driver_id}.")
            return  # Exit after updating the driver
            
    if not driver_found:
        print(f"Driver ID {driver_id} not found.")



def pickup(shipping_id):
    date = datetime.datetime.now()
    update = {
        'status': 'In Transit',
        'pickup time': date.strftime("%c")
    }
    shipping.update_shipping_details(shipping_id, update)

def delivered(shipping_id, driver_id):
    date = datetime.datetime.now()
    update = {
        'status': 'Delivered',
        'delivery time': date.strftime("%c")
    }
    
    # Update the shipping details to reflect the delivery
    shipping.update_shipping_details(shipping_id, update)
    
    # Update driver stats to increment completed deliveries
    driver_stats_update = {
        "deliveries_completed": 1  # Increment deliveries completed by 1
    }
    
    # Call update_driver_stats to increment the value in driver data
    update_driver_stats(driver_id, driver_stats_update)

    

# def accept_shipment(shipping_id):

# Example usage
# To create a new driver:
# create_driver('Cisco', 'Ramon', 'CiscoR', 'Vibe@gmail.com', '08028834967', 'Password', 'vehicle_id', 'PLE-123', 'Camry LE')

# To update stats for a driver:
# update_driver_stats(
#     driver_id="efac2dbf-c543-11ef-ad7e-ccd9ac1c0538",
#     updates={
#         "pending_deliveries":0,
#         "deliveries_completed": 6,
#         "average_delivery_time":"4 hrs",
#         "average_rating": 4.7
#     }
# )

