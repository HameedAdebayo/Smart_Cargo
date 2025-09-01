import uuid
import datetime
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import os
import json
from services_app import users
import pandas as pd
from models import delivery_model_use

# Shared services for shipment
file_name = 'db_files/package_details.json'

def load_shipping_data():
    """Loads tracking data from a JSON file."""
    if not os.path.exists(file_name):
        print("Tracking data file not found. Creating a new file.")
        return []  # Return an empty list if the file doesn't exist

    try:
        with open(file_name, "r") as f:
            data = f.read().strip()
            if not data:
                return []  # Return an empty list if the file is empty
            return json.loads(data)
    except json.JSONDecodeError:
        print("Error decoding JSON. The file may be corrupted or empty.")
        return []  # Return an empty list if JSON is invalid


def save_shipping_data(data):
    """Saves tracking data to a JSON file."""
    with open(file_name, "w") as f:
        json.dump(data, f, indent=4)

def update_shipping_details(shipping_id, updates):
    """Updates the shipping details based on shipping ID."""
    shipping_data = load_shipping_data()
    for index, data in enumerate(shipping_data):
        if data.get("shipping_id") == shipping_id:
            shipping_data[index].update(updates)
            save_shipping_data(shipping_data)
            print(f"Tracking details for {shipping_id} updated successfully.")
            return  # Exit the loop after updating
        else:
            print(f"Tracking ID {shipping_id} not found.")

def remove_shipment(shipping_id):
    """Removes a shipment by its shipping ID."""
    shipping_data = load_shipping_data()
    for index, data in enumerate(shipping_data):
        if data.get("shipping_id") == shipping_id:
            del shipping_data[index]
            save_shipping_data(shipping_data)
            print(f"Tracking ID {shipping_id} has been removed.")
            return
        else:
            print(f"Tracking ID {shipping_id} not found.")

def get_coordinates(location_name):
    """Gets coordinates for a given location name."""
    geolocator = Nominatim(user_agent="sem4project-app/1.0", timeout=10)
    location = geolocator.geocode(location_name)
    if location:
        return (location.latitude, location.longitude)
    else:
        print(f"Could not find coordinates for {location_name}")
        return None
    
def get_distance(pickup_coords, dropoff_coords):
    return geodesic(pickup_coords, dropoff_coords).kilometers

def generate_price(pickup_location, dropoff_location, weight, delivery_method):
    print(weight)

    # Ensure weight is a valid number (int or float)
    try:
        weight = float(weight)  # Convert weight to float
    except ValueError:
        print("Invalid weight value. It must be a number.")
        return None

    pickup_coords = get_coordinates(pickup_location)
    dropoff_coords = get_coordinates(dropoff_location)

    print(f'The pickup coordinates: {pickup_coords}')
    if not pickup_coords or not dropoff_coords:
        print("Could not retrieve coordinates. Price calculation failed.")
        return None

    # Base price per kilometer
    base_rate = 1.0  # $1.0 per km (adjust if needed)

    # Weight surcharge per kilogram
    weight_surcharge = 0.2  # $0.2 per kg (adjust if needed)

    # Delivery method multipliers
    method_multiplier = {
        "standard": 1.0,
        "express": 1.5,
        "same-day": 2.0,
    }

    if delivery_method not in method_multiplier:
        print("Invalid delivery method. Choose from 'standard', 'express', or 'same-day'.")
        return None

    distance = get_distance(pickup_coords, dropoff_coords)
    base_price = distance * base_rate
    weight_cost = weight * weight_surcharge
    total_price = (base_price + weight_cost) * method_multiplier[delivery_method]
    time = get_date_time()
    new_time = time + datetime.timedelta(minutes=130)

    estimated_time = new_time.strftime("%Y-%m-%d %H:%M:%S")

    print(f"The delivery price is: ${total_price:.2f}")
    return total_price, time, estimated_time


def generate_shipping_id():
    """Generates a unique shipping ID."""
    return str(uuid.uuid4())

def get_date_time():
    return datetime.datetime.now()

def convert_minutes_to_hhmmss(minutes):
    # Separate the integer and fractional parts of the minutes
    total_seconds = int(minutes * 60)
    # Use timedelta to convert total seconds into hours, minutes, and seconds
    time_delta = datetime.timedelta(seconds=total_seconds)
    # Return the formatted HH:MM:SS
    return str(time_delta)

def save_details_to_database(s_name, r_name, ship_mode, pickup, drop, weight, price, order_date_time):
    """Saves shipping details to the database and returns tracking ID and price."""
    shipping_id = generate_shipping_id()
    date = datetime.datetime.now()
    new_date = date + datetime.timedelta(days=2)

    pickup_coords = get_coordinates(pickup)
    drop_coords = get_coordinates(drop)
    distance = get_distance(pickup_coords, drop_coords)

    new_data = pd.DataFrame({
    'Time': order_date_time,  # Example: Time in HH:MM:SS
    'Pickup_Time': order_date_time,  # Example: Pickup time in HH:MM:SS
    'Weather': ['Sunny'],  # Weather condition
    'Traffic': ['Low'],  # Traffic condition
    'Vehicle': ['van'],  # Vehicle type
    'Distance': distance,  # Example: distance in km
    })
    estimated_minutes = delivery_model_use.forecast_time(new_data)
    estimated_time = convert_minutes_to_hhmmss(estimated_minutes)

    details = {
        "senders_name": s_name,
        "receivers_name": r_name,
        "shipping_method": ship_mode,
        "pickup_location": pickup,
        "drop_location": drop,
        "shipping_id": shipping_id,
        "price": price,
        "status": "pending",
        "current_data_time": order_date_time,
        "estimated_time": estimated_time,
        "current_location": pickup,
    }

    shipping_data = load_shipping_data()
    shipping_data.append(details)
    save_shipping_data(shipping_data)

    print(f"Shipment created successfully with Tracking ID: {shipping_id}")
    return shipping_id, price, estimated_time


def create_shipment(user_id, s_name, r_name, pickup, drop, weight, ship_mode, price, order_date_time):
    """Creates a new shipment by integrating user input and system logic."""
    shipping_id, price, estimated_time = save_details_to_database(s_name, r_name, ship_mode, pickup, drop, weight, price, order_date_time)
    if shipping_id:
        users.link_shipment_to_user(user_id, shipping_id)
    return shipping_id, estimated_time


def get_shipping_details_by_id(shipping_id):
    """
    Fetches the shipping details for a given shipping ID.

    Args:
        shipping_id (str): The unique identifier of the shipping record.
        shipping_data (list): A list of dictionaries containing shipping information.

    Returns:
        dict: The shipping details matching the given ID, or None if not found.
    """
    shipping_data = load_shipping_data()
    for shipping in shipping_data:
        if shipping.get("shipping_id") == shipping_id:
            print(f"Shipping details for ID {shipping_id} retrieved successfully.")
            return shipping
    print(f"Shipping ID {shipping_id} not found.")
    return None


# create_shipment(
#     user_id='f04f4bc1-c54a-11ef-97c4-ccd9ac1c0538',
#     s_name="alex",
#     r_name="Bob",
#     pickup="Lagos",
#     drop="Abuja",
#     weight=12.5,
#     ship_mode="express"
# )

# new_data = {
#      "status": "in transit",
#      "current_location": "cross river"
# }

# update_shipping_details("e929163e-cdb9-42c1-a664-6cd4b1305b80", new_data)

# remove_shipment("e929163e-cdb9-42c1-a664-6cd4b1305b80")
