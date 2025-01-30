import pandas as pd
from collections import defaultdict
import heapq
from datetime import datetime, timedelta


# Open the CSV file
file_path = '../data/routes_data.csv'
df = pd.read_csv(file_path)

# Function to adjust time because python can't read time beyond 24 hours
def convert_time_to_24hr_format(time_str):
    hours, minutes, seconds = map(int, time_str.split(':'))
    if hours >= 24:
        hours -= 24  # Adjust to 24-hour clock format
        return str(timedelta(hours=hours, minutes=minutes, seconds=seconds))
    return time_str

# Function to convert a time string into a timedelta object
def time_str_to_timedelta(time_str):
    hours, minutes, seconds = map(int, time_str.split(':'))
    return timedelta(hours=hours, minutes=minutes, seconds=seconds)

# Function to check if time1 is within the range [departure_time, arrival_time]
def is_time_within_range(current_time, departure_time, arrival_time):
    format = "%H:%M:%S"
    current_time = convert_time_to_24hr_format(current_time)
    departure_time = convert_time_to_24hr_format(departure_time)
    arrival_time = convert_time_to_24hr_format(arrival_time)
    
    current_time_dt = datetime.strptime(current_time, format)
    departure_time_dt = datetime.strptime(departure_time, format)
    arrival_time_dt = datetime.strptime(arrival_time, format)
    
    # Check if the train is available all the time (departure == arrival)
    if departure_time == arrival_time:
        return True  # Train is available at all times
    
    # Check if current time is within the available time window
    return departure_time_dt <= current_time_dt <= arrival_time_dt

# Function to calculate the waiting time if the current time is before the departure time
def calculate_waiting_time(current_time, departure_time):
    format = "%H:%M:%S"
    current_time = convert_time_to_24hr_format(current_time)
    departure_time = convert_time_to_24hr_format(departure_time)
    
    current_time_dt = datetime.strptime(current_time, format)
    departure_time_dt = datetime.strptime(departure_time, format)
    
    if current_time_dt > departure_time_dt:
        return timedelta(0)  # No waiting time if we're within the availability range
    return departure_time_dt - current_time_dt  # Time to wait before the train departs

# Function to filter routes when trains are available between departure and arrival times
def filter_routes_by_time(df, current_time):
    valid_routes = []
    
    for _, row in df.iterrows():
        departure_time = row['departure_time']
        arrival_time = row['arrival_time']
        
        # If the train is always available or the current time is within the available time window
        if is_time_within_range(current_time, departure_time, arrival_time):
            valid_routes.append(row)
    
    return pd.DataFrame(valid_routes)

# Create a graph using defaultdict, including wait time if necessary
def build_graph(df, current_time):
    graph = defaultdict(dict)
    wait_times = {}  # To store the waiting times and departure times for each edge
    
    for _, row in df.iterrows():
        cities = row['trajet'].split(' - ')
        if len(cities) == 2:
            city1, city2 = cities[0], cities[1]
            
            # Calculate wait time if necessary
            departure_time = row['departure_time']
            arrival_time = row['arrival_time']
            
            # If the train is available at all times, there's no wait time
            if departure_time == arrival_time:
                wait_time = 0
            else:
                wait_time = calculate_waiting_time(current_time, departure_time).total_seconds() / 60.0  # Convert to minutes
            
            # Add edge with wait time + duration
            total_duration = wait_time + int(row['duree'])
            graph[city1][city2] = total_duration
            graph[city2][city1] = total_duration  # The graph is undirected
            
            # Store the wait time and departure time for reporting later
            wait_times[(city1, city2)] = (wait_time, departure_time, row['duree'])
            wait_times[(city2, city1)] = (wait_time, departure_time, row['duree'])
    
    return graph, wait_times

# Dijkstra's algorithm
def dijkstra(graph, start, goal, wait_times):
    queue = [(0, start)]  # (distance, node)
    distances = {start: 0}  # Stores the shortest known distance to each node
    previous_nodes = {start: None}  # Stores the best previous node to reach each node
    visited = set()

    while queue:
        current_distance, current_node = heapq.heappop(queue)

        if current_node == goal:
            path = []
            while current_node:
                path.append(current_node)
                current_node = previous_nodes[current_node]
            return path[::-1], distances[goal]  # Return reversed path and total distance

        if current_node in visited:
            continue

        visited.add(current_node)

        for neighbor, weight in graph[current_node].items():
            distance = current_distance + weight

            if neighbor not in distances or distance < distances[neighbor]:
                distances[neighbor] = distance
                previous_nodes[neighbor] = current_node
                heapq.heappush(queue, (distance, neighbor))

    return None, float('inf')

# Function to get the shortest path from start to goal at the current time
def get_trajet(start, goal, current_time):
    # Filter the dataframe based on the current time
    filtered_df = filter_routes_by_time(df, current_time)

    # If no valid routes are found, return None
    if filtered_df.empty:
        return None, float('inf'), None

    # Build the graph using the filtered data
    graph, wait_times = build_graph(filtered_df, current_time)

    # Run Dijkstra's algorithm to find the shortest path
    path, total_distance = dijkstra(graph, start, goal, wait_times)

    # Collect wait times and departure times along the path
    if path:
        detailed_info = []
        current_time_dt = datetime.strptime(current_time, "%H:%M:%S")
        
        for i in range(len(path) - 1):
            city1 = path[i]
            city2 = path[i+1]
            wait_time, departure_time, duration = wait_times.get((city1, city2), (0, 'N/A', 0))
            
            # Adjust departure time considering the travel time from previous city
            adjusted_departure_time = (current_time_dt + timedelta(minutes=wait_time + int(duration))).time()
            detailed_info.append((city1, city2, wait_time, adjusted_departure_time.strftime('%H:%M:%S')))
            
            # Update the current time after traveling to the next city
            current_time_dt += timedelta(minutes=wait_time + int(duration))
        
        return path, total_distance, detailed_info

    # Return the result
    return path, total_distance, None

def get_trajet_avec_etape(start, etape, goal, current_time):
    """
    Trouve le chemin le plus court de start à goal en passant par une étape intermédiaire.
    Appelle `get_trajet` deux fois : une pour chaque segment.
    """
    # Premier segment : de start à etape
    path_to_etape, distance_to_etape, details_to_etape = get_trajet(start, etape, current_time)
    
    if not path_to_etape:
        print(f"Aucun trajet disponible de {start} à {etape} pour l'heure spécifiée.")
        return None, float('inf'), None

    # Calcul de l'heure d'arrivée à l'étape
    current_time_dt = datetime.strptime(current_time, "%H:%M:%S")
    for _, _, wait_time, duration in details_to_etape:
        current_time_dt += timedelta(minutes=wait_time + int(duration))
    time_at_etape = current_time_dt.strftime("%H:%M:%S")

    # Deuxième segment : de etape à goal
    path_to_goal, distance_to_goal, details_to_goal = get_trajet(etape, goal, time_at_etape)
    
    if not path_to_goal:
        print(f"Aucun trajet disponible de {etape} à {goal} pour l'heure spécifiée.")
        return None, float('inf'), None

    # Combinaison des résultats
    full_path = path_to_etape[:-1] + path_to_goal  # On évite la duplication de l'étape
    total_distance = distance_to_etape + distance_to_goal
    full_details = details_to_etape + details_to_goal

    return full_path, total_distance, full_details


# Example usage of the get_trajet function
# start = 'Gare de Granville'
# goal = 'Gare de Le Havre'
# current_time = "23:00:00"

# path, total_distance, detailed_info = get_trajet(start, goal, current_time)

# # Print the result
# if path:
#     print(f"Le chemin le plus court de {start} à {goal} en partant à {current_time} est: {path}")
#     print(f"La durée totale est: {total_distance} minutes")
    
#     print("\nDétails des trajets :")
#     for info in detailed_info:
#         city1, city2, wait_time, adjusted_departure_time = info
#         print(f"De {city1} à {city2}, temps d'attente : {wait_time} minutes, heure de départ ajustée : {adjusted_departure_time}")
# else:
#     print(f"Aucun chemin disponible de {start} à {goal} pour l'heure spécifiée.")


