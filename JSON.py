
from opcua import Client
import json
from decimal import Decimal, ROUND_HALF_UP


# Serializador personalizado para convertir Decimal a float
def custom_json_serializer(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, (bytes, bytearray)):
        try:
            return obj.decode("utf-8")
        except Exception:
            return obj.hex()
    return str(obj)


# Conectar al servidor OPC UA
def connect_to_server(url):
    try:
        client = Client(url)
        client.connect()
        print(f"Conectado al servidor OPC UA en {url}")
        return client
    except Exception as e:
        print(f"Error al conectar con el servidor: {e}")
        return None

# Cerrar la conexión con el servidor
def disconnect_server(client):
    try:
        client.disconnect()
        print("Conexión cerrada con el servidor OPC UA")
    except Exception as e:
        print(f"Error al desconectar del servidor: {e}")

# Explorar hijos de un nodo y leer valores
def explore_and_read_children(client, node_id):
    try:
        node = client.get_node(node_id)
        children = node.get_children()
        node_data = []

        for child in children:
            try:
                display_name = child.get_display_name().Text
                value = child.get_value()

                # Float → Decimal (2 decimales)
                if isinstance(value, float):
                    value = Decimal(str(value)).quantize(
                        Decimal("0.01"), rounding=ROUND_HALF_UP
                    )

                # Bytes / bytearray → string o hex
                elif isinstance(value, (bytes, bytearray)):
                    try:
                        value = value.decode("utf-8")
                    except Exception:
                        value = value.hex()

                node_data.append({
                    "name": display_name,
                    "value": value
                })

            except Exception:
                node_data.append({
                    "name": child.get_display_name().Text,
                    "value": "Error al leer"
                })

        return node_data

    except Exception as e:
        print(f"Error al explorar los hijos del nodo {node_id}: {e}")
        return []

# Validar datos antes de enviar a la API
def validate_node_data(node_data):
    valid_data = []
    for tag in node_data:
        if "name" in tag and "value" in tag:
            valid_data.append(tag)
        else:
            print(f"Datos inválidos encontrados: {tag}")
    return valid_data

# Parámetros del servidor OPC UA
server_url = "opc.tcp://172.21.1.1:4840"
parent_node_id = "ns=3;s=Outputs"

# URL del endpoint API REST
api_url = "https://zftcgbnpl0.execute-api.us-east-1.amazonaws.com/HMI/electricidad/RDS"

# Conectar al servidor OPC UA y enviar datos al endpoint
client = connect_to_server(server_url)
if client:
    try:
        # Leer datos del nodo
        node_data = explore_and_read_children(client, parent_node_id)
        
        # Validar los datos leídos
        valid_node_data = validate_node_data(node_data)
        
        # Verificar si hay datos válidos antes de enviar
        if valid_node_data:
            # Preparar el payload para la API
            payload = {"tags": valid_node_data}
            
            # Imprimir el payload antes de enviarlo
            print("Payload enviado a la API:")
            print(json.dumps(payload, indent=2, default=custom_json_serializer))
            
            

        else:
            print("No se encontraron datos válidos para enviar a la API.")
    finally:
        disconnect_server(client)