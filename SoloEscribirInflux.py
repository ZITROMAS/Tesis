import influxdb_client
from influxdb_client.client.write_api import SYNCHRONOUS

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

p = influxdb_client.Point("PLC_PRUEBA").tag("SIEMENS", "IP_172.21.1.1").tag("VariablesOut", "XooooooX").field("temperature", 25.3)
write_api.write(bucket=bucket, org=org, record=p)   