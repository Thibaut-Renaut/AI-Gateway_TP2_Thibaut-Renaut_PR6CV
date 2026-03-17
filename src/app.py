import streamlit as st
import google.generativeai as genai
import os
import json
import pandas as pd
import time
from dotenv import load_dotenv

# --- Configuration API ---
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("Clé API introuvable. Veuillez vérifier le fichier .env.")
    st.stop()

genai.configure(api_key=api_key)

# --- Service IA ---
def evaluate_cv_with_gemini(cv_text, criteres_obl, criteres_souh, historique_valides, historique_rejetes, use_few_shot):
    """Évalue un CV via l'API Gemini. Le Few-Shot Learning est optionnel."""
    
    generation_config = {"response_mime_type": "application/json"}
    
    prompt = f"""
    Tu es un recruteur expert. Évalue ce CV de manière stricte et factuelle.
    Critères obligatoires : {criteres_obl}
    Critères souhaitables : {criteres_souh}
    """
    
    if use_few_shot:
        if historique_valides:
            prompt += "\nProfils précédemment VALIDÉS (utilise-les comme référence positive) :\n"
            for cv in historique_valides:
                prompt += f"- Compétences : {', '.join(cv.get('competences', []))}. Score initial : {cv.get('score')}\n"
                
        if historique_rejetes:
            prompt += "\nProfils précédemment REJETÉS (utilise-les comme référence négative) :\n"
            for cv in historique_rejetes:
                prompt += f"- Compétences : {', '.join(cv.get('competences', []))}. Score initial : {cv.get('score')}\n"

    prompt += f"""
    CV à évaluer :
    {cv_text}
    
    Retourne strictement un objet JSON avec cette structure :
    {{
        "competences": ["compétence 1", "compétence 2"],
        "score": <entier entre 0 et 100>,
        "explication": "<Justification directe et factuelle en 2 phrases maximum listant les critères précis atteints ou manquants. Pas de verbosité.>"
    }}
    """
    
    model = genai.GenerativeModel('gemini-2.5-flash', generation_config=generation_config)
    
    try:
        response = model.generate_content(prompt)
        return json.loads(response.text) 
    except Exception as e:
        st.error(f"Erreur d'exécution de l'API : {e}")
        return None

# --- Interface Utilisateur ---
st.set_page_config(page_title="Tri de CVs IA", layout="wide")

if 'criteres_obligatoires' not in st.session_state:
    st.session_state.criteres_obligatoires = ""
if 'criteres_souhaitables' not in st.session_state:
    st.session_state.criteres_souhaitables = ""
if 'cv_list' not in st.session_state:
    st.session_state.cv_list = []
if 'current_cv_index' not in st.session_state:
    st.session_state.current_cv_index = 0
if 'api_call_timestamps' not in st.session_state:
    st.session_state.api_call_timestamps = []

st.title("Système de tri de CVs avec analyse IA")

# --- Barre latérale ---
with st.sidebar:
    st.header("1. Profil recherché")
    st.session_state.criteres_obligatoires = st.text_area("Critères obligatoires", value=st.session_state.criteres_obligatoires)
    st.session_state.criteres_souhaitables = st.text_area("Critères souhaitables", value=st.session_state.criteres_souhaitables)
    
    st.header("2. Paramètres IA")
    use_few_shot = st.checkbox("Activer l'apprentissage continu", value=True, help="L'IA s'ajustera en fonction de vos validations et rejets précédents.")

tab_config, tab_eval, tab_results = st.tabs(["Configuration", "Évaluation", "Résultats"])

# --- ONGLET 1 : CONFIGURATION ---
with tab_config:
    st.subheader("Gestion des fichiers")
    
    upload_disabled = len(st.session_state.criteres_obligatoires.strip()) == 0
    if upload_disabled:
        st.warning("Veuillez définir les critères obligatoires pour autoriser l'importation.")
        
    uploaded_files = st.file_uploader("Importer de nouveaux CVs (.txt)", type="txt", accept_multiple_files=True, disabled=upload_disabled)

    if uploaded_files:
        noms_existants = [cv['nom'] for cv in st.session_state.cv_list]
        ajouts = 0
        for file in uploaded_files:
            if file.name not in noms_existants:
                st.session_state.cv_list.append({
                    "nom": file.name, 
                    "contenu": file.read().decode("utf-8"), 
                    "statut": "À évaluer",
                    "score": None, "explication": None, "competences": []  
                })
                ajouts += 1
        if ajouts > 0:
            st.success(f"{ajouts} nouveau(x) CV(s) importé(s).")

    if st.session_state.cv_list:
        st.write("---")
        st.write("**CVs actuellement en mémoire :**")
        for i, cv in enumerate(st.session_state.cv_list):
            col1, col2 = st.columns([4, 1])
            col1.text(f"- {cv['nom']} ({cv['statut']})")
            if col2.button("Supprimer", key=f"del_{i}"):
                st.session_state.cv_list.pop(i)
                if i <= st.session_state.current_cv_index and st.session_state.current_cv_index > 0:
                    st.session_state.current_cv_index -= 1
                st.rerun()

# --- ONGLET 2 : ÉVALUATION ---
with tab_eval:
    if not st.session_state.cv_list:
        st.info("Aucun CV en mémoire. Veuillez configurer les critères et importer des fichiers.")
    else:
        idx = st.session_state.current_cv_index
        
        if idx < len(st.session_state.cv_list):
            current_cv = st.session_state.cv_list[idx]
            st.subheader(f"Candidat : {current_cv['nom']}")
            
            if current_cv['score'] is None:
                current_time = time.time()
                st.session_state.api_call_timestamps = [t for t in st.session_state.api_call_timestamps if current_time - t < 60]
                
                if len(st.session_state.api_call_timestamps) >= 5:
                    wait_time = int(60 - (current_time - st.session_state.api_call_timestamps[0]))
                    
                    countdown_placeholder = st.empty()
                    for seconds_left in range(wait_time, 0, -1):
                        countdown_placeholder.warning(f"Limite atteinte (5 CVs par minutes). Reprise automatique dans {seconds_left} secondes...")
                        time.sleep(1)
                        
                    countdown_placeholder.empty()
                    st.rerun()
                    
                else:
                    with st.spinner("Analyse en cours..."):
                        st.session_state.api_call_timestamps.append(current_time)
                        valides = [cv for cv in st.session_state.cv_list[:idx] if cv['statut'] == "Validé"] if use_few_shot else []
                        rejetes = [cv for cv in st.session_state.cv_list[:idx] if cv['statut'] == "Rejeté"] if use_few_shot else []
                        
                        resultat_ia = evaluate_cv_with_gemini(
                            current_cv['contenu'], st.session_state.criteres_obligatoires, 
                            st.session_state.criteres_souhaitables, valides, rejetes, use_few_shot
                        )
                        if resultat_ia:
                            st.session_state.cv_list[idx].update({
                                'score': resultat_ia.get('score'),
                                'explication': resultat_ia.get('explication'),
                                'competences': resultat_ia.get('competences')
                            })
                            st.rerun()
            else:
                c1, c2 = st.columns([1, 3])
                c1.metric("Score IA", f"{current_cv['score']}/100")
                c2.info(f"Justification : {current_cv['explication']}")
                st.write(f"**Compétences détectées :** {', '.join(current_cv['competences'])}")
                
                with st.expander("Voir le texte du CV"):
                    st.text(current_cv['contenu'])
                    
                st.write("---")
                col1, col2 = st.columns(2)
                if col1.button("Valider ce profil", use_container_width=True):
                    st.session_state.cv_list[idx]['statut'] = "Validé"
                    st.session_state.current_cv_index += 1
                    st.rerun()
                if col2.button("Rejeter ce profil", use_container_width=True):
                    st.session_state.cv_list[idx]['statut'] = "Rejeté"
                    st.session_state.current_cv_index += 1
                    st.rerun()
        else:
            st.success("Toutes les évaluations sont terminées pour cette session.")

# --- ONGLET 3 : RÉSULTATS ---
with tab_results:
    st.subheader("Synthèse des candidatures")
    if not st.session_state.cv_list:
        st.info("Aucune donnée.")
    elif st.session_state.current_cv_index < len(st.session_state.cv_list):
        st.warning("Évaluation en cours...")
    else:
        # Préparation des données
        df = pd.DataFrame(st.session_state.cv_list)
        df_display = df[["nom", "statut", "score", "competences"]].copy()
        df_display.columns = ["Candidat", "Décision", "Score IA", "Compétences"]
        
        # Nettoyage des données pour l'affichage
        df_display["Compétences"] = df_display["Compétences"].apply(lambda x: ", ".join(x) if isinstance(x, list) else x)
        df_display["Score IA"] = pd.to_numeric(df_display["Score IA"], errors="coerce")
        
        # Fonction de formatage conditionnel
        def coloriser_decision(val):
            if val == "Validé":
                return "color: #00cc66; font-weight: bold;"
            elif val == "Rejeté":
                return "color: #ff4b4b; font-weight: bold;"
            return ""

        tableau_style = df_display.style.map(coloriser_decision, subset=["Décision"])

        st.dataframe(
            tableau_style,
            column_config={
                "Candidat": "Candidat",
                "Décision": "Décision",
                "Score IA": st.column_config.ProgressColumn(
                    "Score IA",
                    format="%d/100",
                    min_value=0,
                    max_value=100
                ),
                "Compétences": "Compétences détectées"
            },
            hide_index=True, 
            use_container_width=True
        )
        
        st.write("---")
        
        if st.button("Nouvelle session", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()