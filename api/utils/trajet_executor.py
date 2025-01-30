import logging
from datetime import datetime
from modules.djikstra_utils import get_trajet_avec_etape
from modules.djikstra_utils import get_trajet
from datetime import datetime


# Préfixe pour les gares
def prefix_station_name(station_name):
    return f"Gare de {station_name}"

# Exécution des trajets
def execute_trajets(data):
    current_time = datetime.now().strftime("%H:%M:%S")
    """
    Exécute les trajets en fonction des données fournies.

    Args:
        data (dict): Les données contenant les villes, étapes, et gares.
        current_time (str): Heure actuelle au format HH:MM:SS.

    Returns:
        list: Une liste de résultats des trajets (succès ou échec).
    """
    results = []

    depart_city = data['depart_city_extracted']
    arrival_city = data['arrival_city_extracted']
    step_cities = data['step_city_extracted']
    departure_stations = data['departure_city_station'].get(depart_city, [])
    arrival_stations = data['arrival_city_station'].get(arrival_city, [])
    step_stations = step_cities.get('step_city_extracted', {})

    # Boucle sur les combinaisons
    for departure_station in departure_stations:
        for arrival_station in arrival_stations:
            departure = prefix_station_name(departure_station)
            arrival = prefix_station_name(arrival_station)

            # Si aucune étape n'est définie
            if not step_stations:
                path, total_distance, detailed_info = get_trajet(departure, arrival, current_time)
                if path:
                    results.append({
                        "type": "simple",
                        "departure": departure,
                        "arrival": arrival,
                        "path": path,
                        "total_distance": total_distance,
                        "details": detailed_info,
                    })
                else:
                    logging.warning(f"Aucun trajet trouvé de {departure} à {arrival}.")
            else:
                # Si des étapes sont définies
                for step_station in step_stations:
                    step = prefix_station_name(step_station)
                    path, total_distance, detailed_info = get_trajet_avec_etape(departure, step, arrival, current_time)
                    if path:
                        results.append({
                            "type": "avec_etape",
                            "departure": departure,
                            "step": step,
                            "arrival": arrival,
                            "path": path,
                            "total_distance": total_distance,
                            "details": detailed_info,
                        })
                    else:
                        logging.warning(f"Aucun trajet trouvé de {departure} à {arrival} via {step}.")
    
        # Retourner le plus court trajet
    if results:
        shortest_trip = min(results, key=lambda x: x["total_distance"])
        return shortest_trip
        
    return results
