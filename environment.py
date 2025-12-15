# environment.py
import time
import threading
import yfinance as yf
import pandas as pd
from datetime import datetime

class RealTimeMarketEnvironment:
    def __init__(self, symbol="BTC-USD", initial_balance=10000.0, update_interval=2, target_profit_pct=5.0):
        self.symbol = symbol
        self.initial_balance = initial_balance
        self.update_interval = update_interval
        self.target_profit_pct = target_profit_pct
        self.balance = float(initial_balance)
        self.shares_held = 0.0
        self.trades = []
        self.running = False
        self.current_price = None
        self.current_time = None
        self.objective_reached = False

        # Chargement des vraies données
        print(f"🔄 Chargement des vraies données pour {symbol}...")
        self.price_stream = self._load_real_data(symbol)
        self.stream_index = 0
        self.total_points = len(self.price_stream)

    def _load_real_data(self, symbol):
        # Charger 7 jours de données à 1m d'intervalle
        data = yf.download(symbol, period="7d", interval="1m")
        if data.empty:
            data = yf.download(symbol, period="1mo", interval="5m")
        if data.empty:
            raise ValueError(f"❌ Impossible de charger les données pour {symbol}")

        # Conversion sûre en Series
        close_data = data['Close']
        if isinstance(close_data, pd.DataFrame):
            close_data = close_data.squeeze()
        return close_data.dropna().tolist()

    def start(self, agent_callback):
        self.running = True
        while self.running and self.stream_index < self.total_points:
            price = self.price_stream[self.stream_index]
            self.current_price = price
            self.current_time = datetime.now()

            action = agent_callback(price, self.balance, self.shares_held)
            self._execute_action(action, price)

            # Vérifier objectif
            net_worth = self.balance + self.shares_held * price
            roi = ((net_worth / self.initial_balance) - 1) * 100
            if roi >= self.target_profit_pct:
                self.objective_reached = True
                self.running = False

            self.stream_index += 1
            time.sleep(self.update_interval)

        self.running = False

    def stop(self):
        self.running = False

    def _execute_action(self, action, price):
        if action == 1 and self.balance > 0:
            spendable = min(self.balance, self.balance * 0.95)
            shares = spendable / price
            self.shares_held += shares
            self.balance -= spendable
            self.trades.append({
                'type': 'buy',
                'price': price,
                'quantity': shares,
                'timestamp': self.current_time,
                'pnl': None,
                'status': 'open'
            })
        elif action == 2 and self.shares_held > 0:
            total_value = self.shares_held * price
            self.balance += total_value
            pnl_total = 0.0
            for trade in self.trades:
                if trade['type'] == 'buy' and trade['status'] == 'open':
                    pnl = (price - trade['price']) * trade['quantity']
                    pnl_total += pnl
                    trade['status'] = 'closed'
            self.trades.append({
                'type': 'sell',
                'price': price,
                'quantity': self.shares_held,
                'timestamp': self.current_time,
                'pnl': pnl_total,
                'status': 'closed'
            })
            self.shares_held = 0.0