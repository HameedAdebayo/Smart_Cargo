import uuid, json, datetime, hashlib

file_name = 'db_files/users.json'

def load_users():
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
    

# method for creating a user    
def create_user(first_name, last_name, user_name, email, phone_number, password):
    # Check if the username already exists
    users = load_users()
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

# method to update user information
def update_user_details(user_id, updates):
    user_data = load_users()
    for index, data in enumerate(user_data):
        if data.get("user_id") == user_id:
            user_data[index].update(updates)
            save_details_to_database(user_data)
            print(f"User details for {user_id} updated successfully.")
            return  # Exit the loop after updating
    else:
        print(f"User ID {user_id} not found.")

def save_user_data(data):
    """Saves user data to a JSON file."""
    with open(file_name, "w") as f:
        json.dump(data, f, indent=4)

def link_shipment_to_user(user_id, shipment_id):
    """Links a shipment ID to a user's profile."""
    users = load_users()
    for index, user in enumerate(users):
        if user.get("user_id") == user_id:
            # Ensure 'shipments_id' exists as a list
            if "shipments_id" not in user:
                users[index]["shipments_id"] = []
            # Append the shipment ID if not already present
            if shipment_id not in users[index]["shipments_id"]:
                users[index]["shipments_id"].append(shipment_id)
            save_user_data(users)
            print(f"Shipment ID {shipment_id} linked to user {user_id}.")
            return  # Exit the loop after updating
        else:
            print(f"User ID {user_id} not found.")



def hashpassword(password):
    return hashlib.sha256(password.encode()).hexdigest()


# Generate unique user ID
def generate_user_id():
    user_id = str(uuid.uuid1())
    return user_id


# Save user details to the database (users.json)
def save_details_to_database(user_details):
    # Load existing data from the file
    data = load_users()

    # Append the new user details to the data list
    data.append(user_details)

    # Write the updated data back to the file
    with open(file_name, 'w') as json_file:
        json.dump(data, json_file, indent=4)

    print('User details saved successfully')

        
def get_user_details(username, password):
    user_data = load_users() 
    for data in user_data:
        if data.get('user_name') == username and data.get('password') == hashpassword(password):
            return data  # Return the matched record immediately
    # If no match is found after checking all records
    print('Invalid username or password')
    return 'Incorrect username or password'


# get_user_details('BenE', 'Password')

# Example usage
# To create a new user:
# create_user('Tony', 'Jonh', 'TonyJ', 'TonyJ@gmail.com', '08028834967', 'Password')
# create_user('Hameed', 'Adebayo', 'HamA', 'Hamster@gmail.com', '08028834967', 'Password')

# # To login with a username and password:
# login('TonyJ', 'Password')
