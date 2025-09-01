import json
import uuid, json, datetime, hashlib


file_name = 'db_files/admins.json'
def load_admins():
    """Loads user data from a JSON file."""
    try:
        with open(file_name, "r") as f:
            users_data = json.load(f)
            return users_data
    except FileNotFoundError:
        print("user data file not found. Creating a new file.")
        return []
    except json.JSONDecodeError:
        print("Error decoding JSON. The file might be corrupted.")
        return []
    

def update_admin_details(user_id, updates):
    user_data = load_admins()
    for index, data in enumerate(user_data):
        if data.get("user_id") == user_id:
            user_data[index].update(updates)
            save_admin_data(user_data)
            print(f"User details for {user_id} updated successfully.")
            return  # Exit the loop after updating
    else:
        print(f"User ID {user_id} not found.")


def save_admin_data(data):
    """Saves tracking data to a JSON file."""
    with open(file_name, "w") as f:
        json.dump(data, f, indent=4)

def hashpassword(password):
    return hashlib.sha256(password.encode()).hexdigest()


# Generate unique user ID
def generate_user_id():
    user_id = str(uuid.uuid1())
    return user_id



def create_user(first_name, last_name, user_name, email, phone_number, password):
    # Check if the username already exists
    users = load_admins()
    for data in users:
        if data.get('user_name') == user_name:
            print('Username already taken. Please choose a different username.')
            return

    # If username is available, create the user
    user_id = generate_user_id()
    date = datetime.datetime.now()
    new_user = {
        "user_id": user_id,
        "first_name": first_name,
        "last_name": last_name,
        "user_name": user_name,
        "email": email,
        "phone": phone_number,
        "password": hashpassword(password),
        "current_data_time": date.strftime("%c"),
        "shipments_id": [],
    }

    # Save the new user details to the file
    save_details_to_database(new_user)

    print(f'User created successfully with username: {user_name}')
    return user_id, email

def save_details_to_database(admin_details):
    # Load existing data from the file
    data = load_admins()

    # Append the new user details to the data list
    data.append(admin_details)

    # Write the updated data back to the file
    with open(file_name, 'w') as json_file:
        json.dump(data, json_file, indent=4)

    print('User details saved successfully')


def remove_user(user_id):
    """Removes a tracking ID from the tracking data."""
    user_data = load_admins()
    for index, data in enumerate(user_data):
        if data.get("user_id") == user_id:
            del user_data[index]
            save_admin_data(user_data)
            print(f"Tracking ID {user_id} has been removed.")


def get_admin_details_by_id(user_id):
    admin_data = load_admins() 
    for index, data in enumerate(admin_data):
        if data.get('user_id') == user_id:
            print(f"details for {user_id} retrieved successfully.")
            return admin_data[index]
        else:
            print(f"driver ID {user_id} not found.")

def get_admin_details(username, password):
    admin_data = load_admins() 
    for data in admin_data:
        if data.get('user_name') == username and data.get('password') == hashpassword(password):
            return data  # Return the matched record immediately
    # If no match is found after checking all records
    print('Invalid username or password')
    return 'Incorrect username or password'