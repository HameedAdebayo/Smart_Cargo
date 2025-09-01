import json
import datetime

def load_data():
    print('This is the data!')

def generate_driver_performance_report(driver_id, trips_data):
  """
  Generates a simple performance report for a driver.

  Args:
    driver_id: The ID of the driver.
    trips_data: A list of dictionaries, where each dictionary represents a trip 
               and contains the following keys:
               - 'driver_id': The ID of the driver for the trip.
               - 'trip_start_time': The start time of the trip.
               - 'trip_end_time': The end time of the trip.
               - 'distance_travelled': The distance travelled during the trip.
               - 'on_time_deliveries': The number of on-time deliveries.
               - 'total_deliveries': The total number of deliveries.

  Returns:
    A dictionary containing the driver's performance metrics:
      - 'driver_id': The ID of the driver.
      - 'total_trips': The total number of trips completed by the driver.
      - 'total_distance_travelled': The total distance travelled by the driver.
      - 'on_time_delivery_rate': The percentage of on-time deliveries.
      - 'average_trip_duration': The average duration of the driver's trips. 
  """

  driver_trips = [trip for trip in trips_data if trip['driver_id'] == driver_id]

  if not driver_trips:
    return None  # No trips found for the driver

  total_trips = len(driver_trips)
  total_distance_travelled = sum(trip['distance_travelled'] for trip in driver_trips)
  total_on_time_deliveries = sum(trip['on_time_deliveries'] for trip in driver_trips)
  total_deliveries = sum(trip['total_deliveries'] for trip in driver_trips)

  if total_deliveries == 0:
    on_time_delivery_rate = 0
  else:
    on_time_delivery_rate = (total_on_time_deliveries / total_deliveries) * 100

  total_trip_duration = 0
  for trip in driver_trips:
    start_time = datetime.datetime.strptime(trip['trip_start_time'], '%Y-%m-%d %H:%M:%S') 
    end_time = datetime.datetime.strptime(trip['trip_end_time'], '%Y-%m-%d %H:%M:%S')
    total_trip_duration += (end_time - start_time).total_seconds()

  if total_trips == 0:
    average_trip_duration = 0
  else:
    average_trip_duration = total_trip_duration / total_trips

  report = {
      'driver_id': driver_id,
      'total_trips': total_trips,
      'total_distance_travelled': total_distance_travelled,
      'on_time_delivery_rate': on_time_delivery_rate,
      'average_trip_duration': average_trip_duration,
  }

  return report



