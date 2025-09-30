import mysql.connector
import pandas as pd
import boto3
from io import StringIO

# Parámetros de conexión
db_config = {
    'host': '172.31.21.233',
    'port': "8005",
    'user': 'root',
    'password': 'utec',
    'database': 'bd_api_employees'
}

# Parámetros de S3
s3_bucket_name = 'nombre-de-tu-bucket'
s3_file_key = 'ruta/del/archivo.csv'

def fetch_data_from_mysql():
    """Conecta a MySQL, obtiene todos los registros de una tabla y los devuelve en un DataFrame"""
    try:
        connection = mysql.connector.connect(**db_config)
        cursor = connection.cursor(dictionary=True)

        query = "SELECT * FROM employees"
        cursor.execute(query)

        rows = cursor.fetchall()
        df = pd.DataFrame(rows)

        return df

    except mysql.connector.Error as err:
        print(f"Error al conectar a MySQL: {err}")
        return None

    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def save_to_csv(df):
    """Guarda el DataFrame como archivo CSV en memoria"""
    csv_buffer = StringIO()
    df.to_csv(csv_buffer, index=False)
    csv_buffer.seek(0)
    return csv_buffer.getvalue()

def upload_to_s3(csv_data):
    """Sube los datos CSV a un bucket S3"""
    try:
        s3_client = boto3.client('s3')

        s3_client.put_object(
            Bucket=s3_bucket_name,
            Key=s3_file_key,
            Body=csv_data,
            ContentType='text/csv'
        )
        print(f"Archivo CSV subido exitosamente a {s3_bucket_name}/{s3_file_key}")

    except Exception as e:
        print(f"Error al subir el archivo a S3: {e}")

def main():
    df = fetch_data_from_mysql()
    if df is not None:
        csv_data = save_to_csv(df)
        upload_to_s3(csv_data)

if __name__ == "__main__":
    main()
