import pandas as pd
import numpy as np

def clean_fraud_data(df):
    #Limpa e padroniza os dados de fraude

    df_clean = df.copy()

    if 'id_transicao' in df_clean.columns:
        df_clean = df_clean.rename(columns={'id_transicao': 'id_transacao'})

    #Convertes os tipos garantindo tipos corretos
    df_clean['data_hora'] = pd.to_datetime(df_clean['data_hora'], errors='coerce')
    df_clean['valor'] = pd.to_numeric(df_clean['valor'], errors='coerce')
    df_clean['id_transacao'] = df_clean['id_transacao'].astype(str)
    df_clean['fraude'] = df_clean['fraude'].astype(bool)

    #Remove valores duplicados
    df_clean = df_clean.drop_duplicates(subset=['id_transacao'], keep='last')

    #Remove linhas com valores ausentes
    df_clean = df_clean.dropna()

    df_clean['hora_dia'] = df_clean['data_hora'].dt.hour
    df_clean['dia_semana'] = df_clean['data_hora'].dt.day_name()

    return df_clean