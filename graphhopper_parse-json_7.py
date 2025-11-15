import requests
import urllib.parse

route_url = "https://graphhopper.com/api/1/route?"
key = "bf0bf3fe-cb56-485d-b5b6-81ea576acd53"

def geocoding(location, key):
    while location == "":
        location = input("Por favor, introduce una ubicación válida: ")

    geocode_url = "https://graphhopper.com/api/1/geocode?"
    
    url_params = {"q": location, "limit": "1", "key": key, "locale": "es"}
    url = geocode_url + urllib.parse.urlencode(url_params)
    
    try:
        replydata = requests.get(url)
        json_data = replydata.json()
        json_status = replydata.status_code

        if json_status == 200 and len(json_data["hits"]) != 0:
            lat = json_data["hits"][0]["point"]["lat"]
            lng = json_data["hits"][0]["point"]["lng"]
            name = json_data["hits"][0]["name"]
            value = json_data["hits"][0]["osm_value"]
            
            country = json_data["hits"][0].get("country", "")
            state = json_data["hits"][0].get("state", "")

            if state and country:
                new_loc = f"{name}, {state}, {country}"
            elif country:
                new_loc = f"{name}, {country}"
            else:
                new_loc = name
            
            print(f"URL de API Geocoding para {new_loc} (Tipo: {value})\n{url}")
        else:
            lat = "null"
            lng = "null"
            new_loc = location
            if json_status != 200:
                error_msg = json_data.get('message', 'Error desconocido')
                print(f"Estado de API Geocode: {json_status}\nMensaje de error: {error_msg}")
    
    except requests.exceptions.RequestException as e:
        print(f"Error de conexión: {e}")
        json_status, lat, lng, new_loc = 500, "null", "null", location
        
    return json_status, lat, lng, new_loc

while True:
    print("\n+++++++++++++++++++++++++++++++++++++++++++++")
    print("Perfiles de vehículo disponibles en Graphhopper:")
    print("+++++++++++++++++++++++++++++++++++++++++++++")
    print("car, bike, foot (coche, bicicleta, a pie)")
    print("+++++++++++++++++++++++++++++++++++++++++++++")
    profile = ["car", "bike", "foot"]
    
    vehicle = input("Introduce un perfil (o 's'/'salir' para terminar): ")
    
    if vehicle.lower() == "salir" or vehicle.lower() == "s":
        break
    elif vehicle in profile:
        pass
    else:
        vehicle = "car"
        print("No se introdujo un perfil válido. Usando 'car' (coche) por defecto.")

    loc1 = input("Ubicación de inicio (o 's'/'salir' para terminar): ")
    if loc1.lower() == "salir" or loc1.lower() == "s":
        break
    orig = geocoding(loc1, key)

    loc2 = input("Destino (o 's'/'salir' para terminar): ")
    if loc2.lower() == "salir" or loc2.lower() == "s":
        break
    dest = geocoding(loc2, key)
    
    print("=====================================================")

    if orig[0] == 200 and dest[0] == 200:
        op = f"&point={orig[1]}%2C{orig[2]}"
        dp = f"&point={dest[1]}%2C{dest[2]}"
        
        route_params = {"key": key, "vehicle": vehicle, "locale": "es"}
        paths_url = route_url + urllib.parse.urlencode(route_params) + op + dp
        
        try:
            paths_reply = requests.get(paths_url)
            paths_status = paths_reply.status_code
            paths_data = paths_reply.json()

            print(f"Estado de API Routing: {paths_status}\nURL de API Routing:\n{paths_url}")
            print("=====================================================")
            print(f"Instrucciones desde {orig[3]} hasta {dest[3]} en {vehicle}")
            print("=====================================================")
            
            if paths_status == 200:
                dist_m = paths_data["paths"][0]["distance"]
                km = dist_m / 1000
                miles = dist_m / 1000 / 1.61
                
                time_ms = paths_data["paths"][0]["time"]
                sec = int(time_ms / 1000 % 60)
                min = int(time_ms / 1000 / 60 % 60)
                hr = int(time_ms / 1000 / 60 / 60)
                
                print("Distancia de viaje: {0:.2f} km / {1:.2f} millas".format(km, miles))
                print("Duración del viaje: {:02d}:{:02d}:{:02d}".format(hr, min, sec))
                print("-----------------------------------------------------")
                print("Narrativa del viaje:")
                
                for each in range(len(paths_data["paths"][0]["instructions"])):
                    path = paths_data["paths"][0]["instructions"][each]["text"]
                    distance_step = paths_data["paths"][0]["instructions"][each]["distance"]
                    
                    km_step = distance_step / 1000
                    miles_step = distance_step / 1000 / 1.61
                    print(f"- {path} ({km_step:.2f} km / {miles_step:.2f} millas)")
                
                print("=====================================================")
            
            else:
                error_msg = paths_data.get('message', 'Ruta no encontrada o error desconocido')
                print(f"Mensaje de error: {error_msg}")
                print("*****************************************************")
        
        except requests.exceptions.RequestException as e:
            print(f"Error de conexión en API Routing: {e}")

print("\n¡Gracias por usar la aplicación! Saliendo...")