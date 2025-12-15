# agent.py
import numpy as np

class DeliberativeTradingAgent:
    def __init__(self, target_profit_pct=5.0, window_short=5, window_long=20, initial_balance=10000.0):
        self.target_profit_pct = target_profit_pct
        self.window_short = window_short
        self.window_long = window_long
        self.initial_balance = initial_balance
        self.price_history = []
        self.actions_log = []

    def reason(self, current_price, balance, shares_held):
        net_worth = balance + shares_held * current_price
        roi = ((net_worth / self.initial_balance) - 1) * 100
        if roi >= self.target_profit_pct:
            return "OBJECTIF_ATTEINT", 0
        if len(self.price_history) < self.window_long:
            return "ATTENTE", 0

        short_ma = np.mean(self.price_history[-self.window_short:])
        long_ma = np.mean(self.price_history[-self.window_long:])
        if short_ma > long_ma:
            return "ACHAT", 1
        elif short_ma < long_ma:
            return "VENTE", 2
        else:
            return "HOLD", 0

    def act(self, price, balance, shares_held):
        decision, action = self.reason(price, balance, shares_held)
        self.price_history.append(price)
        self.actions_log.append({"decision": decision, "action": action, "price": price})
        return action