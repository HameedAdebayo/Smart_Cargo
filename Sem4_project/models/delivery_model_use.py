# import pandas as pd
# import numpy as np
# from tensorflow.keras.models import load_model
# import pickle

# # Load the model, scaler, and label encoders
# model = load_model('models/improved_time_series_model.h5')

# with open('models/scaler.pkl', 'rb') as f:
#     scaler = pickle.load(f)

# with open('models/weather_label_encoder.pkl', 'rb') as f:
#     weather_encoder = pickle.load(f)

# with open('models/traffic_label_encoder.pkl', 'rb') as f:
#     traffic_encoder = pickle.load(f)

# with open('models/vehicle_label_encoder.pkl', 'rb') as f:
#     vehicle_encoder = pickle.load(f)

# # Helper function to convert time to seconds
# def time_to_seconds(time_str):
#     try:
#         time_obj = pd.to_datetime(time_str, format='%H:%M:%S').time()
#         return time_obj.hour * 3600 + time_obj.minute * 60 + time_obj.second
#     except (ValueError, TypeError):
#         return 0  # Return 0 for invalid or missing times

# # Function to forecast delivery time
# def forecast_time(new_data):
#     # Convert time columns to seconds
#     new_data['Time'] = new_data['Time'].apply(time_to_seconds)
#     new_data['Pickup_Time'] = new_data['Pickup_Time'].apply(time_to_seconds)

#     # Encode categorical columns with error handling for unseen labels
#     new_data['Weather'] = new_data['Weather'].apply(lambda x: weather_encoder.transform([x])[0] if x in weather_encoder.classes_ else 0)
#     new_data['Traffic'] = new_data['Traffic'].apply(lambda x: traffic_encoder.transform([x])[0] if x in traffic_encoder.classes_ else 0)
#     new_data['Vehicle'] = new_data['Vehicle'].apply(lambda x: vehicle_encoder.transform([x])[0] if x in vehicle_encoder.classes_ else 0)

#     # Add calculated features
#     new_data['day_of_week'] = (new_data['Time'] // (24 * 3600)) % 7  # Simulate day_of_week based on time
#     new_data['hour_of_day'] = (new_data['Time'] // 3600) % 24  # Simulate hour_of_day based on time
#     new_data['Traffic_Distance'] = new_data['Traffic'] * new_data['Distance']
#     new_data['Weather_Traffic'] = new_data['Weather'] * new_data['Traffic']

#     # Add a dummy `Delivery_Time` column for scaling compatibility
#     new_data['Delivery_Time'] = 0

#     # Ensure column order matches the training
#     expected_columns = ['Distance', 'Time', 'Pickup_Time', 'Weather', 'Traffic', 'Vehicle',
#                         'day_of_week', 'hour_of_day', 'Traffic_Distance', 'Weather_Traffic',
#                         'Delivery_Time']
#     new_data = new_data[expected_columns]

#     # Scale the data
#     new_data_scaled = scaler.transform(new_data)

#     # Reshape for LSTM input
#     new_sequence = np.expand_dims(new_data_scaled, axis=0)

#     # Predict the delivery time
#     predicted_delivery_time = model.predict(new_sequence)

#     # Reverse the scaling
#     predicted_scaled = np.zeros((1, new_data_scaled.shape[1]))
#     predicted_scaled[0, -1] = predicted_delivery_time[0, 0]
#     predicted_original = scaler.inverse_transform(predicted_scaled)

#     # Extract and return delivery time in minutes
#     predicted_delivery_time_minutes = predicted_original[0, -1] / 60
#     return f"Predicted Delivery Time: {predicted_delivery_time_minutes:.2f} minutes"

# # Example input for prediction
# new_data = pd.DataFrame({
#     'Distance': [5],  # Distance in km
#     'Time': ['13:30:00'],  # Current time in HH:MM:SS
#     'Pickup_Time': ['13:45:00'],  # Pickup time in HH:MM:SS
#     'Weather': ['Stormy'],  # Weather condition
#     'Traffic': ['Jam'],  # Traffic condition
#     'Vehicle': ['scooter']  # Vehicle type
# })

# # Call the forecast function
# result = forecast_time(new_data)
# print(result)


import pandas as pd
import numpy as np
from tensorflow.keras.models import load_model
import pickle

# Load the model, scaler, and label encoders
model = load_model('models/improved_time_series_model.h5')

with open('models/scaler.pkl', 'rb') as f:
    scaler = pickle.load(f)

with open('models/weather_label_encoder.pkl', 'rb') as f:
    weather_encoder = pickle.load(f)

with open('models/traffic_label_encoder.pkl', 'rb') as f:
    traffic_encoder = pickle.load(f)

with open('models/vehicle_label_encoder.pkl', 'rb') as f:
    vehicle_encoder = pickle.load(f)

# Helper function to convert time to seconds
def time_to_seconds(time_str):
    try:
        time_obj = pd.to_datetime(time_str, format='%H:%M:%S').time()
        return time_obj.hour * 3600 + time_obj.minute * 60 + time_obj.second
    except (ValueError, TypeError):
        return 0  # Return 0 for invalid or missing times

# Function to forecast delivery time
def forecast_time(new_data):
    # Convert time columns to seconds
    new_data['Time'] = new_data['Time'].apply(time_to_seconds)
    new_data['Pickup_Time'] = new_data['Pickup_Time'].apply(time_to_seconds)

    # Encode categorical columns with error handling for unseen labels
    new_data['Weather'] = new_data['Weather'].apply(lambda x: weather_encoder.transform([x])[0] if x in weather_encoder.classes_ else 0)
    new_data['Traffic'] = new_data['Traffic'].apply(lambda x: traffic_encoder.transform([x])[0] if x in traffic_encoder.classes_ else 0)
    new_data['Vehicle'] = new_data['Vehicle'].apply(lambda x: vehicle_encoder.transform([x])[0] if x in vehicle_encoder.classes_ else 0)

    # Add calculated features
    new_data['day_of_week'] = (new_data['Time'] // (24 * 3600)) % 7  # Simulate day_of_week based on time
    new_data['hour_of_day'] = (new_data['Time'] // 3600) % 24  # Simulate hour_of_day based on time
    new_data['Traffic_Distance'] = new_data['Traffic'] * new_data['Distance']
    new_data['Weather_Traffic'] = new_data['Weather'] * new_data['Traffic']

    # Add a dummy `Delivery_Time` column for scaling compatibility
    new_data['Delivery_Time'] = 0

    # Retrieve expected feature names from the scaler
    expected_columns = scaler.feature_names_in_

    # Ensure column order matches the training
    new_data = new_data[expected_columns]

    # Scale the data
    new_data_scaled = scaler.transform(new_data)

    # Reshape for LSTM input
    new_sequence = np.expand_dims(new_data_scaled, axis=0)

    # Predict the delivery time
    predicted_delivery_time = model.predict(new_sequence)

    # Reverse the scaling
    predicted_scaled = np.zeros((1, new_data_scaled.shape[1]))
    predicted_scaled[0, -1] = predicted_delivery_time[0, 0]
    predicted_original = scaler.inverse_transform(predicted_scaled)

    # Extract and return delivery time in minutes
    predicted_delivery_time_minutes = predicted_original[0, -1] / 60
    print(predicted_delivery_time_minutes)
    return predicted_delivery_time_minutes


# Example input for prediction
new_data = pd.DataFrame({
    'Time': ['19:45:00'],  # Current time in HH:MM:SS
    'Pickup_Time': ['21:30:00'],  # Pickup time in HH:MM:SS
    'Weather': ['Cloudy'],  # Weather condition
    'Traffic': ['High'],  # Traffic condition
    'Vehicle': ['van'],  # Vehicle type
    'Distance': [2.7]  # Distance in km
})

# Call the forecast function
result = forecast_time(new_data)
print(result)
