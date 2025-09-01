from flask import Flask, render_template, request, redirect, url_for, jsonify, flash, g, session, make_response
from flask_cors import CORS
from services_app import shipping, tracking, users, admin, drivers, process_order_date as pod, notifications
from services_app import users
import json
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objs as go




app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_PERMANENT'] = False
CORS(app, supports_credentials=True)


USER_SESSION_FILE = 'db_files/user_session.json'
Current_user_mail = ''

@app.after_request
def add_header(response):
    response.cache_control.no_store = True
    response.cache_control.must_revalidate = True
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

def update_user_session(user_id):
    """
    Updates the user session data in a JSON file.
    Args:
        user_id (str): The ID of the logged-in user.
    """
    date = datetime.now()
    session_data = {
        'current_user_id': user_id,
        'login_time': date.isoformat()  # Save the login time
    }
    with open(USER_SESSION_FILE, 'w') as file:
        json.dump(session_data, file, indent=4)
    print(f"User session updated: {session_data}")

def get_current_user_id():
    """
    Reads the current user ID from the JSON file.
    Returns:
        str: The current user ID, or None if not logged in.
    """
    try:
        with open(USER_SESSION_FILE, 'r') as file:
            session_data = json.load(file)
        return session_data.get('current_user_id')
    except FileNotFoundError:
        return None

@app.route('/')
def login():
    return render_template('login.html')

# @app.route('/login', methods=['POST'])
# def authenticate():
#     data = request.json
#     username = data.get('username')
#     password = data.get('password')
#     is_driver = data.get('is_driver')  # Check if the user is a driver

#     # Authenticate user
#     user_details = users.get_user_details(username, password)
    
#     # Authenticate driver (if is_driver is True)
#     driver_details = None
#     if is_driver:
#         driver_details = drivers.get_driver_details(username, password)
#         Current_user_mail = driver_details['email']

#     # Check if user exists
#     if user_details != 'Incorrect username or password':
#         current_user_id = user_details['user_id']
#         Current_user_mail = user_details['email']
#         update_user_session(current_user_id)  # Store user session in JSON

#         if is_driver and driver_details != 'Incorrect username or password':
#             # If is_driver is True, use driver login
#             message = f"Successful login at {datetime.now()}"
#             notifications.notify_users(current_user_id, "ndianaobot22@gmail.com", message)
#             return jsonify({
#                 'message': 'Login successful',
#                 'user_id': current_user_id,
#                 'redirect_url': '/driver'
#             }), 200
#         elif not is_driver:
#             # If not a driver, proceed with user login
#             message = f"Successful login at {datetime.now()}"
#             notifications.notify_users(current_user_id, "ndianaobot22@gmail.com", message)
#             return jsonify({
#                 'message': 'Login successful',
#                 'user_id': current_user_id,
#                 'redirect_url': '/user'
#             }), 200
#         else:
#             # If user login is successful but driver login failed
#             return jsonify({'message': 'Invalid driver credentials'}), 401
#     elif driver_details != 'Incorrect username or password' and is_driver:
#         # Handle case where user is not found but driver login is successful
#         current_user_id = driver_details['driver_id']
#         update_user_session(current_user_id)  # Store driver session in JSON
#         return jsonify({
#             'message': 'Login successful',
#             'user_id': current_user_id,
#             'redirect_url': f'/driver_dashboard'
#         }), 200

#     else:
#         return jsonify({'message': 'Invalid username or password'}), 401

@app.route('/login', methods=['POST'])
def authenticate():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    is_driver = data.get('is_driver', False)  # Check if the user is a driver
    is_admin = data.get('is_admin', False)  # Check if the user is an admin

    # Authenticate user
    user_details = users.get_user_details(username, password)

    # Authenticate driver (if is_driver is True)
    driver_details = None
    if is_driver:
        driver_details = drivers.get_driver_details(username, password)

    # Authenticate admin (if is_admin is True)
    admin_details = None
    if is_admin:
        admin_details = admin.get_admin_details(username, password)

    # Check if the user exists and determine role-specific routing
    if user_details != 'Incorrect username or password':
        current_user_id = user_details['user_id']
        Current_user_mail = user_details['email']
        update_user_session(current_user_id)  # Store user session in JSON

        if is_admin and admin_details != 'Incorrect username or password':
            # Admin login
            message = f"Successful admin login at {datetime.now()}"
            notifications.notify_users(current_user_id, "ndianaobot22@gmail.com", message)
            return jsonify({
                'message': 'Admin login successful',
                'user_id': current_user_id,
                'redirect_url': '/admin'
            }), 200

        elif is_driver and driver_details != 'Incorrect username or password':
            # Driver login
            message = f"Successful driver login at {datetime.now()}"
            notifications.notify_users(current_user_id, "ndianaobot22@gmail.com", message)
            return jsonify({
                'message': 'Driver login successful',
                'user_id': current_user_id,
                'redirect_url': '/driver_dashboard'
            }), 200

        elif not is_driver and not is_admin:
            # Regular user login
            message = f"Successful user login at {datetime.now()}"
            notifications.notify_users(current_user_id, "ndianaobot22@gmail.com", message)
            return jsonify({
                'message': 'User login successful',
                'user_id': current_user_id,
                'redirect_url': '/user'
            }), 200

        else:
            return jsonify({'message': 'Invalid credentials for the selected role'}), 401

    elif driver_details != 'Incorrect username or password' and is_driver:
        # Driver-only login
        current_user_id = driver_details['driver_id']
        update_user_session(current_user_id)  # Store driver session in JSON
        return jsonify({
            'message': 'Driver login successful',
            'user_id': current_user_id,
            'redirect_url': '/driver_dashboard'
        }), 200

    elif admin_details != 'Incorrect username or password' and is_admin:
        # Admin-only login
        current_user_id = admin_details['user_id']
        update_user_session(current_user_id)  # Store admin session in JSON
        return jsonify({
            'message': 'Admin login successful',
            'user_id': current_user_id,
            'redirect_url': '/admin'
        }), 200

    else:
        return jsonify({'message': 'Invalid username or password'}), 401

    

@app.route('/register_page')
def register_page():
    return render_template('registeration.html')
    
@app.route('/register_user', methods=['POST'])
def register_user():
    data = request.json
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    user_name = data.get('user_name')
    email = data.get('email')
    phone = data.get('phone')
    password = data.get('password')

    # Call the create_user function
    user_id, email= users.create_user(first_name, last_name, user_name, email, phone, password)
    message = f'Thanks {user_name} for choosing us as your shipping partner!'
    notifications.notify_users(user_id, email, message)
    current_user_id = user_id
    update_user_session(current_user_id)
    return jsonify({"message": message, 'redirect_url': f'/user'})

@app.route('/register_admin', methods=['POST'])
def register_admin():
    data = request.json
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    user_name = data.get('user_name')
    email = data.get('email')
    phone = data.get('phone')
    password = data.get('password')
    code = data.get('admin_code')

    # Call the create_user function
    user_id, email= admin.create_user(first_name, last_name, user_name, email, phone, password)
    message = f'Thanks {user_name} for choosing us as your shipping partner!'
    notifications.notify_users(user_id, email, message)
    current_user_id = user_id
    update_user_session(current_user_id)
    return jsonify({"message": message, 'redirect_url': f'/admin'})

@app.route('/register_driver', methods=['POST'])
def register_driver():
    data = request.json
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    user_name = data.get('user_name')
    email = data.get('email')
    phone = data.get('phone')
    password = data.get('password')
    vehicle_id = data.get('vehicle_id')
    vehicle_plates = data.get('vehicle_plates')
    vehicle_name_model = data.get('vehicle_name_model')

    # Call the create_driver function
    drivers_id, email = drivers.create_driver(
        first_name, last_name, user_name, email, phone, password, vehicle_id, vehicle_plates, vehicle_name_model
    )
    message = f'Thanks {user_name} for becoming a part of our family'
    notifications.notify_users(drivers_id, email, message)
    current_user_id = drivers_id
    update_user_session(current_user_id)
    return jsonify({
        'redirect_url': f'/driver_dashboard'
    })

@app.route('/user')
def user_page():
    return render_template('users/index.html')

@app.route('/driver_dashboard')
def driver_dashboard():
    # Get the current logged-in driver's ID
    current_user_id = get_current_user_id()

    # Load all drivers' data
    drivers_data = drivers.load_drivers()

    # Find the current driver's information
    driver_info = next((driver for driver in drivers_data if driver['driver_id'] == current_user_id), None)

    if not driver_info:
        flash("Driver not found!")
        print("Driver not found in data.")
        return redirect(url_for('login'))

    # Load all shipping data
    shipping_data = shipping.load_shipping_data()

    # Filter the shipping data:
    # - Include data with 'status' set to 'pending'
    # - Include data with 'status' set to 'in transit' only if the shipping ID is in the driver's 'deliveries' list
    filtered_shipping_data = [
        shipment for shipment in shipping_data
        if shipment['status'] == 'pending' or 
           (shipment['status'] == 'In Transit' and shipment['shipping_id'] in driver_info['deliveries'])
    ]

    # Render the dashboard with filtered shipping data
    return render_template('drivers/index.html', driver_info=driver_info, shipping_data=filtered_shipping_data)


@app.route('/user/ship')
def ship():
    return render_template('users/shipping.html')

@app.route('/user/track')
def track():
    return render_template('users/tracking.html')

@app.route('/user/service')
def service():
    return render_template('users/service.html')

@app.route('/user/logout')
def user_logout():
    return render_template('users/logout.html')

from flask import render_template, session, redirect, url_for

@app.route('/driver_profile')
def driver_profile():
    driver_id = get_current_user_id()
    if not driver_id:
        return redirect(url_for('login'))
    
    # Fetch driver details by ID
    driver_details = drivers.get_driver_details_by_id(driver_id)
    if not driver_details:
        # Handle case where driver details are not found
        return "Driver details not found", 404

    # Pass driver details to the template
    return render_template('drivers/profile.html', driver=driver_details)

@app.route('/driver_logout')
def driver_logout():
    return render_template('drivers/logout.html')

# admin codes
@app.route('/admin/users')
def admin_view_users():
    users_data = users.load_users()
    return render_template('admin/userSelect.html', users_data=users_data)
@app.route('/admin/users/user_details')

@app.route('/api/users', methods=['GET'])
def get_users():
    """API to fetch users as JSON data."""
    users_data = users.load_users()
    return jsonify(users_data)

@app.route('/api/orders', methods=['GET'])
def get_orders():
    """API to fetch users as JSON data."""
    shipping_data = shipping.load_shipping_data()
    return jsonify(shipping_data)

@app.route('/api/drivers', methods=['GET'])
def get_drivers():
    """API to fetch users as JSON data."""
    drivers_data = drivers.load_drivers()
    return jsonify(drivers_data)


@app.route('/admin/driver')
def admin_view_drivers():
    return render_template('admin/home.html')
@app.route('/admin/orders')
def admin_view_orders():
    return render_template('admin/order2.html')
@app.route('/admin/orderSummary')
def admin_view_orders_summary():
    user_id = request.args.get('user_id')  # Retrieve the user ID from the query parameter
    users_data = users.load_users()

    # Find the specific user's data based on the user_id
    user_data = next((user for user in users_data if str(user['user_id']) == user_id), None)

    if not user_data:
        return "User not found", 404

    # Pass the specific user's data to the template
    return render_template('admin/orderSummary.html', user_data=user_data)

@app.route('/admin/notifications')
def admin_view_notifications():
    shipping_data = shipping.load_shipping_data()
    return render_template('admin/notification.html', shipping_data=shipping_data)

@app.route('/admin/settings')
def admin_view_settings():
    driver_data = drivers.load_drivers()
    return render_template('admin/setting.html', driver_data=driver_data)


@app.route('/shipping/price', methods=['POST'])
def calculate_shipping_price():
    """Calculate the shipping price and send it to the user for confirmation."""
    data = request.json
    pickup_location = data.get('pickupLocation')
    drop_location = data.get('dropLocation')
    package_details = data.get('packageDetails')
    delivery_method = data.get('deliveryMethod')
    weight = data.get('weight')

    if pickup_location and drop_location and package_details and delivery_method and weight:
        price, date, estimated_time = shipping.generate_price(pickup_location, drop_location, weight, delivery_method)
        if price:
            return jsonify({"message": "Price calculated", "price": price, "date":date, "eta":estimated_time})
        else:
            return jsonify({"error": "Failed to calculate price"}), 400
    else:
        return jsonify({"error": "All fields are required"}), 400


@app.route('/shipping', methods=['POST'])
def process_shipping():
    """Create the shipment only if the user has accepted the price."""
    current_user_id = get_current_user_id()
    data = request.json
    senders_name = data.get('sendersName')
    receivers_name = data.get('receiversName')
    pickup_location = data.get('pickupLocation')
    drop_location = data.get('dropLocation')
    package_details = data.get('packageDetails')
    delivery_method = data.get('deliveryMethod')
    accepted_price = data.get('price')
    weight = data.get('weight')
    order_date_time = data.get('order_date_time')

    try:
        order_date_time_obj = pod.process_order_date_time(order_date_time)
    except (ValueError, TypeError) as e:
        return jsonify({"error": f"Invalid order_date_time format: {e}"}), 400

    # Validate all required fields
    if all([senders_name, receivers_name, pickup_location, drop_location, package_details,
            delivery_method, accepted_price, weight, order_date_time_obj]):
        tracking_id, estimated_time = shipping.create_shipment(
            current_user_id,
            senders_name,
            receivers_name,
            pickup_location,
            drop_location,
            weight,
            delivery_method,
            accepted_price,
            order_date_time_obj
        )
        if tracking_id:
            notifications.notify_users(current_user_id, "ndianaobot22@gmail.com", tracking_id)
            return jsonify({"message": "Shipping processed", "tracking_id": tracking_id, "estimated_time": estimated_time})
        else:
            return jsonify({"error": "Failed to create shipment"}), 400
    else:
        return jsonify({"error": "All fields are required"}), 400

    
    
@app.route('/tracking', methods=['POST'])
def process_tracking():
    data = request.json
    tracking_id = data.get('trackingId')
    if tracking_id:
        tracking_data = tracking.track_package(tracking_id)
        print(tracking_data)
        if tracking_data:
            current_location = tracking_data['current_location']
            eta = tracking_data['eta']
            drop = tracking_data['drop_location']
            current_coords = shipping.get_coordinates(current_location)
            drop_coords = shipping.get_coordinates(drop)
            print(current_coords)
            print(drop_coords)
            return jsonify({"current_location": current_location, "ETA": eta, "current_coords": current_coords, "drop_coords": drop_coords})
        else:
            return jsonify({"status": "Tracking ID not found"}), 404
    else:
        return jsonify({"status": "Tracking ID is required"}), 400


@app.route('/start_delivery/<shipping_id>', methods=['POST'])
def accept(shipping_id):
    # Get the driver_id from the request body
    data = request.get_json()

    # Mocking the current user ID (replace with your actual logic to get the logged-in driver's ID)
    current_user_id = get_current_user_id()  # Get the current driver's ID
    driver_id = current_user_id

    if not shipping_id or not driver_id:
        return jsonify({"status": "error", "message": "Missing driver_id or shipping_id"}), 400

    # Get shipping details using the helper method
    shipping_details = shipping.get_shipping_details_by_id(shipping_id)

    if not shipping_details:
        return jsonify({"status": "error", "message": "Shipping ID not found"}), 404

    # Link the shipment to the driver
    drivers.link_shipment_to_driver(driver_id, shipping_id)

    # Notify users (mocked function call)
    notifications.notify_users(current_user_id, "driver@example.com", "Delivery accepted successfully!")

    pickup_location = shipping_details.get("pickup_location")
    drop_location = shipping_details.get("drop_location")

    pickup_coords = shipping.get_coordinates(pickup_location)
    drop_coords = shipping.get_coordinates(drop_location)

    # Return the pickup and drop locations to the frontend
    return jsonify({
        "status": "success",
        "message": "Delivery accepted successfully",
        "pickup_coords": pickup_coords,
        "drop_coords": drop_coords
    })



@app.route('/pickup/<shipping_id>', methods=['POST'])
def pickup(shipping_id):
    if shipping_id:
        # Call the driver.pickup() method to handle the pickup action
        current_user_id = get_current_user_id()
        drivers.pickup(shipping_id)
        notifications.notify_users(current_user_id, Current_user_mail, "This is my season of vistory!")
        return jsonify({"status": "success", "message": "Pickup marked successfully"})
    return jsonify({"status": "error", "message": "No shipping_id provided"}), 400



@app.route('/delivered/<shipping_id>', methods=['POST'])
def delivered(shipping_id):
    if shipping_id:
        current_user_id = get_current_user_id()
        # Update the delivery as completed
        drivers.delivered(shipping_id, current_user_id)

        # Notify users (notification logic remains the same)
        notifications.notify_users(current_user_id, Current_user_mail, "This is my season of victory!")
        
        return jsonify({"status": "success", "message": "Delivery marked successfully"})
    
    return jsonify({"status": "error", "message": "No shipping_id provided"}), 400



@app.route('/logout')
def user_logout_confirmed():
    print( "You have been logged out!")
    session.clear()  # Terminate session
    response = redirect(url_for('login'))
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return redirect(url_for('login'))

data = {
    "month": ["2023-01", "2023-02", "2023-03", "2023-04", "2023-05", "2023-06"],
    "completed_deliveries": [120, 135, 150, 160, 145, 155],
    "canceled_orders": [5, 8, 4, 6, 7, 3],
    "revenue": [5000, 5400, 6000, 6500, 6200, 6700],
    "average_delivery_time": [30, 28, 27, 25, 26, 24],
}

# @app.route('/admin')
# def admin_page():
#     return render_template('admin/home.html')

@app.route("/admin")
def admin_page():
    # Convert data to a DataFrame
    df = pd.DataFrame(data)
    df["month"] = pd.to_datetime(df["month"])

    # Deliveries Bar Chart
    deliveries_chart = go.Figure()
    deliveries_chart.add_trace( 
        go.Bar(
            x=df["month"],
            y=df["completed_deliveries"],
            name="Completed Deliveries",
            marker_color="blue",
        )
    )
    deliveries_chart.add_trace(
        go.Bar(
            x=df["month"],
            y=df["canceled_orders"],
            name="Canceled Orders",
            marker_color="red",
        )
    )
    deliveries_chart.update_layout(
        barmode="stack",
        title="Deliveries Overview",
        xaxis_title="Month",
        yaxis_title="Number of Deliveries",
        template="plotly_dark",
        title_x=0.5,
        height=400,
        width=900   
    )

    # Render HTML page with charts
    return render_template(
        "admin/home.html",
        deliveries_chart=deliveries_chart.to_html(full_html=False),
    )


if __name__ == '__main__':
    app.run(debug=True)
