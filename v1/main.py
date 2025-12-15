# main.py
from utils import load_data
from environment import TradingEnvironment
from agent import RuleBasedAgent
import matplotlib.pyplot as plt

def main():
    # Charger les données
    print("Chargement des données...")
    data = load_data("BTC-USD", period="6mo")  # ou "AAPL", "^GSPC", etc.
    print(f"Données chargées : {len(data)} points")

    # Initialiser
    env = TradingEnvironment(data, initial_balance=10000)
    agent = RuleBasedAgent(window_short=5, window_long=20)

    # Démarrer la simulation
    obs = env.reset()
    while True:
        if obs is None:
            break
        action = agent.act(obs['price'])
        obs, reward, done = env.step(action)
        if done:
            break

    # Résultats
    final_worth = env.net_worth_history[-1]
    print(f"\nSolde initial : ${env.initial_balance:,.2f}")
    print(f"Valeur finale : ${final_worth:,.2f}")
    print(f"Rendement : {((final_worth / env.initial_balance) - 1) * 100:.2f}%")

    # Graphique
    plt.figure(figsize=(12, 6))
    plt.plot(env.net_worth_history, label="Valeur du portefeuille")
    plt.title("Performance de l'agent de trading")
    plt.xlabel("Pas de temps")
    plt.ylabel("Valeur ($)")
    plt.legend()
    plt.grid()
    plt.show()

if __name__ == "__main__":
    main()