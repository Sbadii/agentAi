# app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import time
import threading
from environment import RealTimeWebSocketEnvironment
from agent import DeliberativeTradingAgent

st.set_page_config(page_title="Trading Réel — WebSocket", layout="wide")
st.title("⚡ Agent de Trading — Données Réelles en Temps Réel (WebSocket)")

if "env" not in st.session_state:
    st.session_state.env = None
    st.session_state.running = False

symbol = st.sidebar.selectbox("Actif (Binance)", ["BTCUSDT", "ETHUSDT", "SOLUSDT"])
initial_balance = st.sidebar.number_input("Solde ($)", value=10000.0)
target_pct = st.sidebar.number_input("Objectif (%)", value=5.0)

if st.button("▶️ Démarrer avec WebSocket") and not st.session_state.running:
    env = RealTimeWebSocketEnvironment(symbol=symbol, initial_balance=initial_balance, target_profit_pct=target_pct)
    agent = DeliberativeTradingAgent(target_profit_pct=target_pct, initial_balance=initial_balance)
    st.session_state.env = env
    st.session_state.agent = agent
    st.session_state.running = True

    def run():
        env.start(lambda price, balance, shares: agent.act(price, balance, shares))
    threading.Thread(target=run, daemon=True).start()
    st.success("✅ Connexion WebSocket établie ! Données en temps réel.")

if st.session_state.running or st.session_state.env:
    env = st.session_state.env
    if env and env.current_price:
        net_worth = env.balance + env.shares_held * env.current_price
        roi = ((net_worth / env.initial_balance) - 1) * 100

        col1, col2, col3 = st.columns(3)
        col1.metric("Prix", f"${env.current_price:,.2f}")
        col2.metric("Solde (Cash)", f"${env.balance:,.2f}")
        col3.metric("Valeur totale", f"${net_worth:,.2f}", f"{roi:+.2f}%")

        if len(env.price_history) > 10:
            fig, ax = plt.subplots(figsize=(12, 3))
            ax.plot(env.price_history, color='red', linewidth=1.2)
            ax.set_title(f"📈 {symbol} — Flux WebSocket en direct", fontsize=12)
            ax.set_facecolor('white')
            ax.grid(True, linestyle='--', alpha=0.3)
            st.pyplot(fig)

        if env.trades:
            df = pd.DataFrame(env.trades[-10:])
            df["Prix"] = df["price"].round(2)
            df["P&L"] = df["pnl"].apply(lambda x: f"${x:.2f}" if pd.notnull(x) else "—")
            st.dataframe(df[["type", "Prix", "P&L"]], use_container_width=True, hide_index=True)

        if env.objective_reached:
            st.success("🎯 Objectif atteint !")

    time.sleep(0.5)
    st.rerun()
else:
    st.info("Cliquez sur **Démarrer** pour recevoir les prix réels en temps réel via Binance WebSocket.")