# app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import time
import threading
from environment import RealTimeMarketEnvironment
from agent import DeliberativeTradingAgent

st.set_page_config(page_title="Agent Trading — Vraies Données", layout="wide")
st.title("🌐 Agent de Prise de Décision en Trading Simulé — Données Réelles (RAO)")

if "env" not in st.session_state:
    st.session_state.env = None
    st.session_state.running = False

# Configuration
st.sidebar.header("⚙️ Configuration")
symbol = st.sidebar.selectbox("Actif réel", ["BTC-USD", "ETH-USD", "GC=F", "AAPL", "^GSPC"])
initial_balance = st.sidebar.number_input("Solde initial ($)", value=10000.0)
target_pct = st.sidebar.number_input("Objectif de profit (%)", value=5.0, min_value=0.1)
update_interval = st.sidebar.slider("Intervalle (sec)", 1, 10, 2)
window_short = st.sidebar.slider("MA courte", 2, 30, 5)
window_long = st.sidebar.slider("MA longue", 10, 100, 20)

# Contrôle
col1, col2 = st.columns(2)
start_btn = col1.button("▶️ Démarrer avec vraies données")
stop_btn = col2.button("⏹️ Arrêter")

if start_btn and not st.session_state.running:
    try:
        env = RealTimeMarketEnvironment(
            symbol=symbol,
            initial_balance=initial_balance,
            update_interval=update_interval,
            target_profit_pct=target_pct
        )
        agent = DeliberativeTradingAgent(
            target_profit_pct=target_pct,
            window_short=window_short,
            window_long=window_long,
            initial_balance=initial_balance
        )
        st.session_state.env = env
        st.session_state.agent = agent
        st.session_state.running = True

        def run():
            env.start(lambda price, balance, shares: agent.act(price, balance, shares))
        threading.Thread(target=run, daemon=True).start()
        st.success(f"✅ Données réelles chargées (BTC ≈ $90,000 en 2025). Démarrage...")

    except Exception as e:
        st.error(f"❌ Erreur : {e}")

if stop_btn:
    if st.session_state.env:
        st.session_state.env.stop()
    st.session_state.running = False
    st.warning("⏹️ Simulation arrêtée.")

# Boucle principale avec rafraîchissement complet
if st.session_state.running or st.session_state.env:
    env = st.session_state.env
    if env and env.current_price is not None:
        current_price = env.current_price
        net_worth = env.balance + env.shares_held * current_price
        roi = ((net_worth / env.initial_balance) - 1) * 100

        # Barre de progression
        progress = min(100, max(0, roi / env.target_profit_pct * 100))
        st.progress(int(progress), text=f"🎯 Objectif : +{env.target_profit_pct:.1f}% | Actuel : {roi:+.2f}%")

        # Métriques
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Prix", f"${current_price:,.2f}")
        col2.metric("Solde (Cash)", f"${env.balance:,.2f}")
        col3.metric("Actifs", f"{env.shares_held:.6f}")
        col4.metric("Valeur totale", f"${net_worth:,.2f}", f"{roi:+.2f}%")

        # Graphique
        if len(env.price_stream) > 10:
            fig, ax = plt.subplots(figsize=(12, 4))
            prices = env.price_stream[:env.stream_index]
            ax.plot(prices, color='red', linewidth=1.5)
            ax.set_title(f"📈 {symbol} — Données réelles (RAO Loop)", fontsize=14)
            ax.set_facecolor('white')
            ax.grid(True, linestyle='--', alpha=0.3)
            st.pyplot(fig)

        # Journal des actions
        st.subheader("📋 Journal des Actions (Buy / Sell)")
        if env.trades:
            df = pd.DataFrame(env.trades)
            df["Type"] = df["type"].str.upper()
            df["Prix"] = df["price"].round(2)
            df["P&L"] = df["pnl"].apply(lambda x: f"${x:.2f}" if pd.notnull(x) else "—")
            df["Heure"] = df["timestamp"].dt.strftime("%H:%M:%S")
            st.dataframe(df[["Type", "Prix", "P&L", "Heure"]], use_container_width=True, hide_index=True)
        else:
            st.info("Aucune action encore effectuée.")

        if env.objective_reached:
            st.success("🎉 Objectif atteint avec de vraies données !")

    # Rafraîchissement complet de toute la page
    time.sleep(update_interval)
    st.rerun()
else:
    st.info("Cliquez sur **Démarrer avec vraies données** pour charger les prix réels (ex. BTC ≈ $90,000).")