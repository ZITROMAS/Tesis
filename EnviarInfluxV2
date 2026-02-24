import influxdb_client
import influxdb_client, os, time
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
from opcua import Client
import json
from decimal import Decimal, ROUND_HALF_UP

PLCS = [
    {
        "name": "ASRS32_PALLETS",
        "type": "SIEMENS",
        "opc_url": "opc.tcp://172.21.1.1:4840",
        "node_id": "ns=3;s=Outputs"
    },
    {
        "name": "ROBOTERMONTAGE",
        "type": "SIEMENS",
        "opc_url": "opc.tcp://172.21.3.1:4840",
        "node_id": "ns=3;s=Outputs"
    },
    {
        "name": "BRANCH_MAG_BACK",
        "type": "SIEMENS",
        "opc_url": "opc.tcp://172.21.4.1:4840",
        "node_id": "ns=3;s=Outputs"
    },
    {
        "name": "LABELING",
        "type": "SIEMENS",
        "opc_url": "opc.tcp://172.21.6.1:4840",
        "node_id": "ns=3;s=Outputs"
    },
    {
        "name": "PICK_BY_LIGHT",
        "type": "SIEMENS",
        "opc_url": "opc.tcp://172.21.7.1:4840",
        "node_id": "ns=3;s=Outputs"
    },
    {
        "name": "BYPASS_PRESS",
        "type": "SIEMENS",
        "opc_url": "opc.tcp://172.21.5.1:4840",
        "node_id": "ns=3;s=Outputs"
    },
    {
        "name": "BUFROB_B",
        "type": "SIEMENS",
        "opc_url": "opc.tcp://172.21.8.11:4840",
        "node_id": "ns=3;s=Outputs"
    },
    {
        "name": "SIEMENS_EXTRA_1",
        "type": "SIEMENS",
        "opc_url": "opc.tcp://172.21.3.60:4840",
        "node_id": "ns=3;s=Outputs"
    },
    {
        "name": "SIEMENS_EXTRA_2",
        "type": "SIEMENS",
        "opc_url": "opc.tcp://172.21.8.60:4840",
        "node_id": "ns=3;s=Outputs"
    },
    {
        "name": "FESTO_1",
        "type": "FESTO",
        "opc_url": "opc.tcp://172.21.8.60:4840",
        "node_id": "ns=2;s=Outputs"
    },
    {
        "name": "FESTO_2",
        "type": "FESTO",
        "opc_url": "opc.tcp://172.21.9.60:4840",
        "node_id": "ns=2;s=Outputs"
    }
]

FESTO_VARIABLES = [
    {
        "name": "ActivePowerL1",
        "node_id": "ns=4;s=|var|CPX-E-CEC-C1.Application.GVL.PowerMeter.ActivePowerL1.value"
    },
    {
        "name": "ActivePowerL2",
        "node_id": "ns=4;s=|var|CPX-E-CEC-C1.Application.GVL.PowerMeter.ActivePowerL2.value"
    },
    {
        "name": "ActivePowerL3",
        "node_id": "ns=4;s=|var|CPX-E-CEC-C1.Application.GVL.PowerMeter.ActivePowerL3.value"
    },
    {
        "name": "Pressure",
        "node_id": "ns=4;s=|var|CPX-E-CEC-C1.Application.GVL.PressureSensor.Pressure.value"
    },
    {
        "name": "Flow",
        "node_id": "ns=4;s=|var|CPX-E-CEC-C1.Application.GVL.FlowSensor.Flow.value"
    }
]


# Cache de valores enviados
last_values = {}
last_sent_time = {}

# Tiempo máximo sin cambios (5 minutos)
MAX_INTERVAL = 300  # segundos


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
def explore_and_read_children(client, plc):
    node = client.get_node(plc["node_id"])

    for child in node.get_children():
        try:
            name = child.get_display_name().Text
            value = child.get_value()

            if isinstance(value, bool):
                value = int(value)
            elif isinstance(value, float):
                value = Decimal(str(value)).quantize(Decimal("0.01"))
            elif not isinstance(value, (int, Decimal)):
                continue

            send_data(plc["name"], plc["type"], name, value)

        except Exception:
            continue

#Funcion para enviar datos

def send_data(plc_name, plc_type, display_name, value):
    current_time = time.time()
    key = f"{plc_name}:{display_name}"

    last_value = last_values.get(key)
    last_time = last_sent_time.get(key, 0)

    if last_value != value or (current_time - last_time) >= MAX_INTERVAL:

        # Forzar SIEMPRE float
        value_float = float(value)

        p = (
            influxdb_client.Point("PLC_DATA")
            .tag("plc_name", plc_name)
            .tag("plc_type", plc_type)
            .tag("variable", display_name)
            .field("value_f", value_float)
        )

        write_api.write(bucket=bucket, org=org, record=p)

        last_values[key] = value
        last_sent_time[key] = current_time

        print(f"[{plc_name}] {display_name} → {value_float}")
        
#Leer variables de PLC Festo
def read_festo_variables(client, plc):
    for var in FESTO_VARIABLES:
        try:
            node = client.get_node(var["node_id"])
            value = node.get_value()

            # Cast igual que antes
            if isinstance(value, bool):
                value = int(value)
            elif isinstance(value, float):
                value = Decimal(str(value)).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                )
            elif not isinstance(value, (int, Decimal)):
                continue

            send_data(
                plc_name=plc["name"],
                plc_type=plc["type"],
                display_name=var["name"],
                value=value
            )

        except Exception as e:
            print(f"[{plc['name']}] Error leyendo {var['name']}: {e}")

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


clients = {}

try:
    # Conectar todos
    for plc in PLCS:
        c = connect_to_server(plc["opc_url"])
        if c:
            clients[plc["name"]] = c

    print("Monitoreando todos los PLCs (Ctrl+C para salir)")

    while True:
        for plc in PLCS:
            client = clients.get(plc["name"])
            if not client:
                continue

            if plc["type"] == "SIEMENS":
                explore_and_read_children(client, plc)

            elif plc["type"] == "FESTO":
                read_festo_variables(client, plc)

        time.sleep(2)

except KeyboardInterrupt:
    print("Detenido por el usuario")

finally:
    for c in clients.values():
        disconnect_server(c)
