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

# Explorar hijos de un nodo y leer valores
def explore_and_read_children(client, node_id):
    try:
        node = client.get_node(node_id)
        children = node.get_children()
        print(f"Hijos del nodo {node_id}:")
        
        node_data = []
        for child in children:
            try:
                child_node_id = child.nodeid.to_string()
                display_name = child.get_display_name().Text
                value = child.get_value()
                print(f"{display_name}: {value}")
                node_data.append({
                    "Node ID": child_node_id,
                    "Display Name": display_name,
                    "Value": value
                })
            except Exception as e:
                print(f"{child.get_display_name().Text}: Error al leer valor")
                node_data.append({
                    "Node ID": child.nodeid.to_string(),
                    "Display Name": child.get_display_name().Text,
                    "Value": "Error al leer"
                })
        
        # Convertir a DataFrame y retornar
        df = pd.DataFrame(node_data)
        return df

    except Exception as e:
        print(f"Error al explorar los hijos del nodo {node_id}: {e}")
        return None

# Parámetros de conexión
server_url = "opc.tcp://172.21.1.1:4840"
parent_node_id = "ns=3;s=Outputs"
child_node_id = "ns=3;s=Outputs"

# Conectar al servidor y realizar operaciones
client = connect_to_server(server_url)
if client:
    # Obtener la clase del nodo principal
    get_node_class(client, parent_node_id)
    
    # Explorar hijos del nodo principal y leer valores
    node_data_df = explore_and_read_children(client, parent_node_id)
    if node_data_df is not None:
        print("\nDatos de los nodos guardados en archivo CSV")
        
        # Guardar los datos en un archivo CSV
        output_file = "opcua_node_data.csv"
        node_data_df.to_csv(output_file, index=False)
        print(f"Datos de los nodos guardados en {output_file}")
    
    # Desconectar del servidor
    disconnect_server(client)