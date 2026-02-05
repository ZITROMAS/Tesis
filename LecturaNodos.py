from opcua import Client
import pandas as pd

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

# Obtener la clase del nodo
def get_node_class(client, node_id):
    try:
        node = client.get_node(node_id)
        node_class = node.get_node_class()
        print(f"Clase del nodo {node_id}: {node_class}")
        return node_class
    except Exception as e:
        print(f"Error al obtener la clase del nodo {node_id}: {e}")
        return None

# Explorar hijos de un nodo
def explore_children(client, node_id):
    try:
        node = client.get_node(node_id)
        children = node.get_children()
        print(f"Hijos del nodo {node_id}:")
        for child in children:
            print(f" - {child.nodeid.to_string()} ({child.get_display_name().Text})")
        return children
    except Exception as e:
        print(f"Error al explorar los hijos del nodo {node_id}: {e}")
        return None

# Leer el valor de un nodo
def read_node_value(client, node_id):
    try:
        node = client.get_node(node_id)
        value = node.get_value()
        display_name = node.get_display_name().Text
        print(f"Nodo: {node_id} ({display_name}) -> Valor: {value}")
        return value
    except Exception as e:
        print(f"Error al leer el nodo {node_id}: {e}")
        return None

# Parámetros de conexión
server_url = "opc.tcp://172.21.1.1:4840"
parent_node_id = "ns=3;s=Outputs"
child_node_id = "ns=3;s=\"xF0_5Hz\""


# Conectar al servidor y realizar operaciones
client = connect_to_server(server_url)
if client:
    # Obtener la clase del nodo principal
    get_node_class(client, parent_node_id)
    
    # Explorar hijos del nodo principal
    explore_children(client, parent_node_id)
    
    # Leer el valor del nodo hijo específico
    a=read_node_value(client, child_node_id)
    
    # Desconectar del servidor
    disconnect_server(client)