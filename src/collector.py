import pandas as pd
from faker import Faker
import random
import os
import time
import boto3
from dotenv import load_dotenv


load_dotenv()  # Carrega as variáveis de ambiente do arquivo .env

#Iniciando o gerador de dados sinteticos
fake = Faker('pt_BR')
buffer = [] #lista para armazenar as transações antes de salvar
BATCH_SIZE = 200 #tamanho do lote para salvar os dados

def executar_coleta_batch(n_transacoes=200):
    """Função que será chamada pelo Airflow para gerar um lote fixo."""
    print(f"Iniciando coleta de {n_transacoes} transações para o Airflow...")
    batch_dados = [gerar_transacao() for _ in range(n_transacoes)]
    salvar_dados(batch_dados)
    print("Coleta finalizada com sucesso.")

def gerar_transacao():
    #Gerar uma transação de cartão de crédito sintética

    return {
        'id_transacao': fake.uuid4(),
        'id_cliente': fake.random_int(min=1000, max=9999),
        'valor': round(random.uniform(10.0, 5000.0), 2),
        'estado': fake.state_abbr(),
        'data_hora': fake.date_time_this_month().isoformat(),
        'categoria': random.choice(['eletrônicos', 'roupas', 'alimentação', 'viagens', 'outros']),
        'fraude': random.choices([True, False], weights=[0.05, 0.95])[0]
    }

def upload_to_s3(file_path, object_name):
    #Envia o arquivo para o S3 e deleta o local após sucesso.
    s3_client = boto3.client(
        's3',
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
    )
    try:
        bucket_name = os.getenv('BUCKET_NAME')
        s3_client.upload_file(file_path, bucket_name, object_name)
        print(f"Sucesso: {object_name} enviado para S3.")
        
        # Limpando arquivos locais
        os.remove(file_path)
        print(f"Arquivo local {file_path} removido para economizar espaço.")
        
    except Exception as e:
        print(f"Erro ao enviar para S3: {e}")


def salvar_dados(dados, pasta='data'):
    #Salvar os dados em formato Parquet
    if not os.path.exists(pasta):
        os.makedirs(pasta)
    
    df = pd.DataFrame(dados)

    timestamp = time.strftime("%Y_%m_%d_%H_%M_%S")
    filename = f"transacoes_{timestamp}.parquet"
    caminho = os.path.join(pasta, filename)

    df.to_parquet(caminho, index=False)
    upload_to_s3(caminho, filename)
    print(f"Batch de {len(dados)} transações salvo em: {filename} no S3")

if __name__ == "__main__":
    print("Iniciando o coletor de dados sintéticos...")
    try:
        while True:
            transacao = gerar_transacao()
            buffer.append(transacao)

            if len(buffer) >= BATCH_SIZE:
                salvar_dados(buffer)
                buffer.clear()  # Limpa o buffer após salvar

            time.sleep(0.3)  # Simula um intervalo entre as transações
    except KeyboardInterrupt:
        if buffer:
            salvar_dados(buffer)
        print("Coletor de dados interrompido pelo usuário.")
