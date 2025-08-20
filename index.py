import streamlit as st
import pandas as pd
import datetime
import json
import os

st.set_page_config(page_title="💰 Objectif 3M DZD / mois", layout="wide")

DATA_FILE = "transactions_data.json"   # fichier de sauvegarde interne

# ------------------------------
# Charger les données sauvegardées
# ------------------------------
if "transactions" not in st.session_state:
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            st.session_state.transactions = json.load(f)
    else:
        st.session_state.transactions = []

objectif_mensuel = 3_000_000
mois_actuel = datetime.date.today().strftime("%B %Y")

# ------------------------------
# Ajouter une transaction
# ------------------------------
st.sidebar.header("➕ Ajouter une opération")
type_txn = st.sidebar.radio("Type", ["Revenu", "Dépense"])
montant = st.sidebar.number_input("Montant (DZD)", min_value=0.0, step=100.0)
desc = st.sidebar.text_input("Description")
date_txn = st.sidebar.date_input("Date", datetime.date.today())

if st.sidebar.button("Ajouter"):
    st.session_state.transactions.append(
        {"date": str(date_txn), "type": type_txn, "montant": montant, "desc": desc}
    )
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(st.session_state.transactions, f, indent=2, ensure_ascii=False)
    st.sidebar.success("✅ Ajouté et sauvegardé !")
    st.rerun()

# ------------------------------
# Tableau + suppression
# ------------------------------
st.header(f"📊 Suivi — {mois_actuel}")

if st.session_state.transactions:
    df = pd.DataFrame(st.session_state.transactions)

    st.write("### Liste des opérations")
    for i, row in df.iterrows():
        col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 4, 2])
        col1.write(row["date"])
        col2.write(row["type"])
        col3.write(f"{row['montant']:,.0f} DZD")
        col4.write(row["desc"])
        if col5.button("🗑️ Supprimer", key=f"del_{i}"):
            st.session_state.transactions.pop(i)
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(st.session_state.transactions, f, indent=2, ensure_ascii=False)
            st.rerun()

    total_revenu = df[df["type"] == "Revenu"]["montant"].sum()
    total_depense = df[df["type"] == "Dépense"]["montant"].sum()
    epargne = total_revenu - total_depense
else:
    total_revenu, total_depense, epargne = 0, 0, 0
    st.info("Aucune transaction pour le moment. Ajoute-en depuis la barre de gauche.")

# ------------------------------
# Résultats
# ------------------------------
col1, col2, col3 = st.columns(3)
col1.metric("💵 Revenus", f"{total_revenu:,.0f} DZD")
col2.metric("💸 Dépenses", f"{total_depense:,.0f} DZD")
col3.metric("🏦 Épargne nette", f"{epargne:,.0f} DZD")

progression = min((epargne / objectif_mensuel) * 100, 100)
st.subheader(f"🎯 Objectif mensuel : {objectif_mensuel:,.0f} DZD")
st.progress(int(progression))
st.caption(f"Avancement : {progression:.2f}%")

if epargne >= objectif_mensuel:
    st.success(f"🎉 Objectif atteint ! Surplus : {epargne - objectif_mensuel:,.0f} DZD")
else:
    st.warning(f"⚠️ Il manque {objectif_mensuel - epargne:,.0f} DZD pour atteindre ton objectif.")
