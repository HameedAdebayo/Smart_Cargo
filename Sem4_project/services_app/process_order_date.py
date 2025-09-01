from datetime import datetime

def process_order_date_time(order_date_time):
    try:
        # Parse the incoming datetime string
        parsed_date_time = datetime.strptime(order_date_time, '%a, %d %b %Y %H:%M:%S %Z')
        
        # Convert it to the desired format if needed
        formatted_date_time = parsed_date_time.strftime('%Y-%m-%d %H:%M:%S')
        return formatted_date_time
    except ValueError as e:
        return {"error": f"Invalid order_date_time format: {str(e)}"}
