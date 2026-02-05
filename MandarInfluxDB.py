import influxdb_client
import influxdb_client, os, time
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
from opcua import Client
import json
from decimal import Decimal, ROUND_HALF_UP


bucket = "JaveData"
org = "Pruebas"
token = "2QdP2lOKB2guEbem6g89rTNL637vdQ7qSbgsB94ISglLujrH58SfEFe0mVZQLssw5g6-NPGLogj1oqEfBrjf1Q=="
# Store the URL of your InfluxDB instance
url="http://localhost:8086"

client = influxdb_client.InfluxDBClient(
    url=url,
    token=token,
    org=org
)

# Write script
write_api = client.write_api(write_options=SYNCHRONOUS)

 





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

                # ---- CASTEOS Y FILTROS ----

                # Bool → int (False=0, True=1)
                if isinstance(value, bool):
                    value = int(value)

                # Float → Decimal (2 decimales)
                elif isinstance(value, float):
                    value = Decimal(str(value)).quantize(
                        Decimal("0.01"), rounding=ROUND_HALF_UP
                    )

                # Bytes / bytearray → DESCARTAR (terminan siendo string)
                elif isinstance(value, (bytes, bytearray)):
                    continue

                # Strings → DESCARTAR
                elif isinstance(value, str):
                    continue

                # Tipos permitidos finales
                elif not isinstance(value, (int, Decimal)):
                    continue

                # ---- ENVÍO A INFLUX ----
                send_data(display_name, value)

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

def send_data(display_name, value):
    p = (
        influxdb_client.Point("PLC_PRUEBA_02_2")
        .tag("SIEMENS", "IP_172.21.1.1")
        .tag("VariablesOut", display_name)
        .field(display_name, value)
    )
    write_api.write(bucket=bucket, org=org, record=p)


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
#PODRIAMOS PONEER LA FUNCION DE LEER NODOS A QUE BUSQUE EL NODO Outputs de los plc Siemens y que de una los vincule de una vez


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