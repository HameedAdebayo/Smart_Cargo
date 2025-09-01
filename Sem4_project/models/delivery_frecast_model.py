import geopy.distance
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import MinMaxScaler, LabelEncoder
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, LSTM, GRU, Dropout, BatchNormalization
from tensorflow.keras.callbacks import EarlyStopping, LearningRateScheduler
from tensorflow.keras.optimizers import Adam
import math
from sklearn.metrics import mean_squared_error
import pickle

# Load the dataset
df = pd.read_csv(r"C:\Users\Dell\Downloads\delivery\amazon_delivery.csv", encoding='ISO-8859-1')

# Preprocessing the data
# Drop null values
df = df.dropna()

# Label encoding for categorical variables
weather_encoder = LabelEncoder()
traffic_encoder = LabelEncoder()
vehicle_encoder = LabelEncoder()

df['Weather'] = weather_encoder.fit_transform(df['Weather'])
df['Traffic'] = traffic_encoder.fit_transform(df['Traffic'])
df['Vehicle'] = vehicle_encoder.fit_transform(df['Vehicle'])

# Calculate distance between pickup and dropoff
def calculate_distance(p_lat, p_long, d_lat, d_long):
    pickup_coords = (p_lat, p_long)
    drop_coords = (d_lat, d_long)
    return geopy.distance.geodesic(pickup_coords, drop_coords).kilometers

df['Distance'] = df.apply(lambda row: calculate_distance(row['Store_Latitude'], row['Store_Longitude'],
                                                        row['Drop_Latitude'], row['Drop_Longitude']), axis=1)


# Extract temporal features
df['Order_Order_Date'] = pd.to_datetime(df['Order_Order_Date'])
df['hour_of_day'] = df['Order_Order_Date'].dt.hour
df['day_of_week'] = df['Order_Order_Date'].dt.dayofweek

# Drop unused columns
df = df.drop(['Agent_Age', 'Agent_Rating', 'Order_ID', 'Area', 'Category',
              'Store_Latitude', 'Store_Longitude', 'Drop_Latitude', 'Drop_Longitude',
              'Order_Order_Date'], axis=1)

# Convert time strings to seconds
def time_to_seconds(time_str):
    try:
        time_obj = pd.to_datetime(time_str, format='%H:%M:%S').time()
        return time_obj.hour * 3600 + time_obj.minute * 60 + time_obj.second
    except (ValueError, TypeError):
        return 0

df['Time'] = df['Time'].apply(time_to_seconds)
df['Pickup_Time'] = df['Pickup_Time'].apply(time_to_seconds)
df['Delivery_Time'] = df['Delivery_Time'] * 60  # Convert delivery time to seconds

# Add interaction features
df['Weather_Traffic'] = df['Weather'] * df['Traffic']
df['Traffic_Distance'] = df['Traffic'] * df['Distance']

columns = [col for col in df.columns if col != 'Delivery_Time'] + ['Delivery_Time']
df = df[columns]

print(df.columns)
# Scale the data
scaler = MinMaxScaler()
df_scaled = scaler.fit_transform(df)

# Split the scaled data into train and test sets
train_size = int(len(df_scaled) * 0.65)
train_data = df_scaled[:train_size]
test_data = df_scaled[train_size:]

# Create sequences for LSTM input
def create_sequences(data, seq_length):
    X, y = [], []
    for i in range(len(data) - seq_length):
        X.append(data[i:i + seq_length])
        y.append(data[i + seq_length, -1])  # Target value (last column)
    return np.array(X), np.array(y)

# Sequence length
seq_length = 5

# Create sequences for training and testing
X_train, y_train = create_sequences(train_data, seq_length)
X_test, y_test = create_sequences(test_data, seq_length)

# Build the LSTM model
model = Sequential()
model.add(LSTM(128, return_sequences=False, input_shape=(seq_length, X_train.shape[2])))
model.add(Dropout(0.2))
model.add(BatchNormalization())
# model.add(GRU(64, return_sequences=True))
# model.add(Dropout(0.2))
# model.add(BatchNormalization())
# model.add(LSTM(32, return_sequences=False))
# model.add(Dropout(0.2))
model.add(Dense(64, activation='relu'))
model.add(Dense(32, activation='relu'))
model.add(Dense(1))

# Compile the model
optimizer = Adam(learning_rate=0.001)
model.compile(optimizer=optimizer, loss='mean_squared_error', metrics=['mean_absolute_error'])

# Callbacks
callbacks = [
    EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True),
    LearningRateScheduler(lambda epoch: 0.001 * (0.9 ** epoch))
]

# Train the model
history = model.fit(X_train, y_train, validation_data=(X_test, y_test), epochs=50, batch_size=16, callbacks=callbacks)

# Evaluate the model
test_loss, test_mae = model.evaluate(X_test, y_test)
print(f"Test Loss: {test_loss}, Test MAE: {test_mae}")

# Save the model
model.save('models/improved_time_series_model.h5')

# Save the scaler
with open('models/scaler.pkl', 'wb') as f:
    pickle.dump(scaler, f)
    # Save each LabelEncoder for Weather, Traffic, and Vehicle
with open('models/weather_label_encoder.pkl', 'wb') as f:
    pickle.dump(weather_encoder, f)
with open('models/traffic_label_encoder.pkl', 'wb') as f:
    pickle.dump(traffic_encoder, f)
with open('models/vehicle_label_encoder.pkl', 'wb') as f:
    pickle.dump(vehicle_encoder, f)

# Make predictions
train_predict = model.predict(X_train)
test_predict = model.predict(X_test)

# Calculate RMSE
train_rmse = math.sqrt(mean_squared_error(y_train, train_predict))
test_rmse = math.sqrt(mean_squared_error(y_test, test_predict))
print("Train RMSE:", train_rmse)
print("Test RMSE:", test_rmse)

# Plot training history
plt.figure(figsize=(12, 6))
plt.plot(history.history['loss'], label='Training Loss')
plt.plot(history.history['val_loss'], label='Validation Loss')
plt.legend()
plt.title("Training vs Validation Loss")
plt.show()

# Plot predictions vs actual
plt.figure(figsize=(12, 6))
plt.plot(test_predict, label='Predicted Delivery Time')
# plt.plot(y_test, label='Actual Delivery Time')
plt.legend()
plt.title("Predictions vs Actual")
plt.show()
