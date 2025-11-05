import streamlit as st
import pandas as pd
import json
from pathlib import Path

st.set_page_config(page_title="Agente IA - Série A (Fictício)", page_icon="⚽", layout="centered")

st.title("🤖 Agente IA — Base Fictícia Série A (1990-2025)")
st.markdown("""
Este é um agente conversacional que responde perguntas sobre uma base **fictícia** de partidas/estatísticas da Série A.
Os datasets estão em `data/` (players_goals.csv, goalkeepers_defenses.csv, teams_streaks.csv).

**Exemplos de perguntas que você pode fazer:**
- Quem são os jogadores com maior número de gols?
- Liste os goleiros com maior número de defesas.
- Quem são os goleiros com menor número de defesas?
- Quais times tiveram a maior sequência de vitórias?
- Quais times tiveram a maior sequência de derrotas?
""")

DATA_DIR = Path("data")

@st.cache_data
def load_data():
    pg = pd.read_csv(DATA_DIR / "players_goals.csv")
    gk = pd.read_csv(DATA_DIR / "goalkeepers_defenses.csv")
    ts = pd.read_csv(DATA_DIR / "teams_streaks.csv")
    return pg, gk, ts

players_goals, goalkeepers_defenses, teams_streaks = load_data()

# Show data quick access
with st.expander("👀 Visualizar datasets"):
    st.subheader("Players - Gols")
    st.dataframe(players_goals)
    st.subheader("Goalkeepers - Saves")
    st.dataframe(goalkeepers_defenses)
    st.subheader("Teams - Streaks")
    st.dataframe(teams_streaks)

st.markdown("---")
st.subheader("Converse com o agente (perguntas em português)")

if "history" not in st.session_state:
    st.session_state.history = []

def answer_query(query: str) -> dict:
    q = query.lower().strip()
    # Simple intent matching
    if "gols" in q or "artilheiro" in q or "maior número de gols" in q or "quem tem mais gols" in q:
        # return top scorers overall and by season
        top_overall = players_goals.sort_values("goals", ascending=False).head(10)
        return {"intent": "top_gols", "text": f"Top jogadores por gols (fictício):\n{top_overall.to_dict(orient='records')}"}
    if "goleiro" in q or "goleiros" in q or "defesas" in q:
        if "maior" in q or "mais" in q:
            top_saves = goalkeepers_defenses.sort_values("saves", ascending=False).head(10)
            return {"intent": "goleiros_mais_defesas", "text": f"Goleiros com maior número de defesas (fictício):\n{top_saves.to_dict(orient='records')}"}
        if "menor" in q or "menos" in q:
            bottom_saves = goalkeepers_defenses.sort_values("saves", ascending=True).head(10)
            return {"intent": "goleiros_menos_defesas", "text": f"Goleiros com menor número de defesas (fictício):\n{bottom_saves.to_dict(orient='records')}"}
    if "vitóri" in q or "vitorias consecutivas" in q or "maior sequência de vitórias" in q:
        top_wins = teams_streaks.sort_values("longest_win_streak", ascending=False).head(10)
        return {"intent": "times_mais_vitorias", "text": f"Times com maior sequência de vitórias (fictício):\n{top_wins.to_dict(orient='records')}"}
    if "derrot" in q or "derrotas consecutivas" in q or "maior sequência de derrotas" in q:
        top_losses = teams_streaks.sort_values("longest_lose_streak", ascending=False).head(10)
        return {"intent": "times_mais_derrotas", "text": f"Times com maior sequência de derrotas (fictício):\n{top_losses.to_dict(orient='records')}"}
    # generic fallback: try to find keywords in datasets
    # search players
    if any(name.lower() in q for name in players_goals['player'].tolist()):
        hits = players_goals[players_goals['player'].str.lower().isin([n for n in players_goals['player'].tolist() if n.lower() in q])]
        if not hits.empty:
            return {"intent": "player_info", "text": f"Informação sobre jogador(s):\n{hits.to_dict(orient='records')}"}
    # If nothing matched
    return {"intent": "unknown", "text": "Desculpe, não entendi. Pergunte por 'maior número de gols', 'goleiros com maior número de defesas', 'goleiros com menor número de defesas', 'maior sequência de vitórias' ou 'maior sequência de derrotas'."}

# Chat input
query = st.text_input("Digite sua pergunta aqui e pressione Enter")

if query:
    res = answer_query(query)
    st.session_state.history.append({"query": query, "response": res})
    # Display nicely
    if res["intent"].startswith("goleiros") or res["intent"].startswith("top_gols") or res["intent"].startswith("times"):
        st.write(res["text"])
    else:
        st.info(res["text"])

# Show history
if st.session_state.history:
    st.markdown("### 💬 Histórico de conversas")
    for i, h in enumerate(reversed(st.session_state.history[-10:])):
        st.write(f"**Você:** {h['query']}")
        st.write(f"**Agente:** {h['response']['text']}")
        st.write("---")

st.markdown("---")
st.write("📥 Você pode baixar os datasets utilizados abaixo:")
col1, col2, col3 = st.columns(3)
with col1:
    st.download_button("Baixar players_goals.csv", data=players_goals.to_csv(index=False), file_name="players_goals.csv", mime="text/csv")
with col2:
    st.download_button("Baixar goalkeepers_defenses.csv", data=goalkeepers_defenses.to_csv(index=False), file_name="goalkeepers_defenses.csv", mime="text/csv")
with col3:
    st.download_button("Baixar teams_streaks.csv", data=teams_streaks.to_csv(index=False), file_name="teams_streaks.csv", mime="text/csv")

st.markdown("**Observação:** os dados aqui são fictícios e servem apenas para demonstração do agente.")
