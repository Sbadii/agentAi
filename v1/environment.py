# environment.py
import threading
from binance import ThreadedWebsocketManager
from datetime import datetime

class RealTimeWebSocketEnvironment:
    def __init__(self, symbol="BTCUSDT", initial_balance=10000.0, target_profit_pct=5.0):
        self.symbol = symbol.upper()
        self.initial_balance = initial_balance
        self.target_profit_pct = target_profit_pct
        self.balance = float(initial_balance)
        self.shares_held = 0.0
        self.trades = []
        self.current_price = None
        self.price_history = []
        self.running = False
        self.ws_manager = None
        self.objective_reached = False
        self.max_history = 500  # Limite mémoire

    def start(self, agent_callback):
        self.running = True
        self.ws_manager = ThreadedWebsocketManager()
        self.ws_manager.start()
        self.ws_manager.start_symbol_ticker_socket(
            callback=self._on_price_update,
            symbol=self.symbol
        )

        # Boucle de décision indépendante
        while self.running:
            if self.current_price is not None:
                action = agent_callback(self.current_price, self.balance, self.shares_held)
                self._execute_action(action, self.current_price)

                # Vérification d'objectif
                net_worth = self.balance + self.shares_held * self.current_price
                roi = ((net_worth / self.initial_balance) - 1) * 100
                if roi >= self.target_profit_pct:
                    self.objective_reached = True
                    self.running = False

            threading.Event().wait(0.5)  # Décision toutes les 500 ms

    def _on_price_update(self, msg):
        """Mise à jour du prix en temps réel (environ toutes les 100–500 ms)"""
        if 'c' in msg:
            price = float(msg['c'])
            self.current_price = price
            self.price_history.append(price)
            if len(self.price_history) > self.max_history:
                self.price_history.pop(0)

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
                'timestamp': datetime.now(),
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
                'timestamp': datetime.now(),
                'pnl': pnl_total,
                'status': 'closed'
            })
            self.shares_held = 0.0

    def stop(self):
        self.running = False
        if self.ws_manager:
            self.ws_manager.stop()