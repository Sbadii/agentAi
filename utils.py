# utils.py
from binance.client import Client
import pandas as pd

def load_binance_data(symbol="BTCUSDT", interval="1m", limit=1000):
    """
    Charge les dernières données haute fréquence depuis Binance.
    - symbol: 'BTCUSDT', 'ETHUSDT', etc.
    - interval: '1m', '5m', '15m'
    - limit: max 1000 points (gratuit)
    """
    client = Client()  # Pas besoin de clé pour les données publiques
    klines = client.get_klines(symbol=symbol, interval=interval, limit=limit)
    
    # Convertir en DataFrame
    df = pd.DataFrame(klines, columns=[
        'timestamp', 'open', 'high', 'low', 'close', 'volume',
        'close_time', 'quote_asset_volume', 'number_of_trades',
        'taker_buy_base', 'taker_buy_quote', 'ignore'
    ])
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    df['close'] = df['close'].astype(float)
    return df['close'].tolist(), df['timestamp'].tolist()