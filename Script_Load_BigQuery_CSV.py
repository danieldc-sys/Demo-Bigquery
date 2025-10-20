import pandas as pd
from google.cloud import bigquery

#Configurar el cliente de BigQuery
client = bigquery.Client()

#Definir los nombres para tu proyecto en BigQuery

project_id = "atomic-griffin-475719-e4"
dataset_name = "ventas_autos"
table_name = "registros_ventas"


table_id = f"{project_id}.{dataset_name}.{table_name}"

#Leer CSV con pandas

try:
    df = pd.read_csv("autos_vendidos_chile.csv")
    print("Archivo CSV leído correctamente.")
except FileNotFoundError:
    print("Error: No se encontró el archivo 'autos_vendidos.csv'. Asegúrate de que esté en el lugar correcto.")
    exit()

#Crear el Dataset en BigQuery (si no existe)

dataset_id = f"{project_id}.{dataset_name}"
dataset = bigquery.Dataset(dataset_id)
dataset.location = "southamerica-west1" # Puedes elegir la ubicación que prefieras

try:
    client.create_dataset(dataset, timeout=30)
    print(f"Se creó el dataset '{dataset_name}'.")
except Exception as e:
    if "Already Exists" in str(e):
        print(f"El dataset '{dataset_name}' ya existe.")
    else:
        print(f"Error al crear el dataset: {e}")


#Configurar y ejecutar el trabajo de carga de datos
job_config = bigquery.LoadJobConfig(
    # Detectar columans y esquemas de manera automatica
    autodetect=True,
    # sobrescribir la tabla en caso de que exista
    write_disposition="WRITE_TRUNCATE",
)

#Iniciar el trabajo de carga
load_job = client.load_table_from_dataframe(
    df, table_id, job_config=job_config
)

# Esperar a que el trabajo termine
load_job.result()

#Confirmar que los datos se cargaron
destination_table = client.get_table(table_id)
print(f"¡Listo! Se cargaron {destination_table.num_rows} filas en la tabla '{table_name}'.")