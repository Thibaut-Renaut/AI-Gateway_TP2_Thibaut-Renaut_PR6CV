import streamlit as st
import google.generativeai as genai
import os
import json
from dotenv import load_dotenv

# --- Configuration API ---
# Chargement des variables d'environnement depuis le fichier .env
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("Clé API introuvable. Veuillez vérifier le fichier .env.")
    st.stop()

genai.configure(api_key=api_key)

# --- Service IA ---
def evaluate_cv_with_gemini(cv_text, criteres_obl, criteres_souh):
    """Évalue un CV via l'API Gemini et retourne un dictionnaire JSON structuré."""
    
    # Contrainte de format : JSON
    generation_config = {"response_mime_type": "application/json"}
    
    # Définition du prompt système et du schéma de sortie attendu
    prompt = f"""
    Tu es un recruteur expert. Évalue ce CV en fonction des critères suivants.
    Critères obligatoires (très important) : {criteres_obl}
    Critères souhaitables (bonus) : {criteres_souh}
    
    CV à évaluer :
    {cv_text}
    
    Retourne strictement un objet JSON avec cette structure exacte :
    {{
        "competences": ["compétence 1 extraite", "compétence 2 extraite"],
        "score": <un nombre entier entre 0 et 100>,
        "explication": "<Une justification claire et vérifiable du score, basée sur les critères>"
    }}
    """
    
    # Instanciation du modèle
    model = genai.GenerativeModel('gemini-2.5-flash', generation_config=generation_config)
    
    try:
        response = model.generate_content(prompt)
        # Désérialisation de la réponse JSON en dictionnaire Python
        return json.loads(response.text) 
    except Exception as e:
        st.error(f"Erreur d'exécution de l'API : {e}")
        return None

# --- Interface Utilisateur ---

st.set_page_config(page_title="Tri de CVs IA", layout="wide")

# Initialisation des états de session (session_state)
if 'criteres_obligatoires' not in st.session_state:
    st.session_state.criteres_obligatoires = ""
if 'criteres_souhaitables' not in st.session_state:
    st.session_state.criteres_souhaitables = ""
if 'cv_list' not in st.session_state:
    st.session_state.cv_list = []
if 'current_cv_index' not in st.session_state:
    st.session_state.current_cv_index = 0

st.title("Système de tri de CVs avec apprentissage")

# Sidebar : Configuration des critères de recherche
with st.sidebar:
    st.header("1. Profil recherché")
    st.session_state.criteres_obligatoires = st.text_area("Critères obligatoires", value=st.session_state.criteres_obligatoires)
    st.session_state.criteres_souhaitables = st.text_area("Critères souhaitables", value=st.session_state.criteres_souhaitables)

# Zone principale : Upload de fichiers
st.header("2. Upload des CVs (Format Texte)")
uploaded_files = st.file_uploader("Chargez les CVs", type="txt", accept_multiple_files=True)

# Déclenchement de l'analyse IA au chargement de nouveaux fichiers
if uploaded_files and len(st.session_state.cv_list) == 0:
    with st.spinner('Analyse des CVs par l\'IA en cours...'):
        for file in uploaded_files:
            content = file.read().decode("utf-8")
            
            # Appel au service d'évaluation
            resultat_ia = evaluate_cv_with_gemini(
                content, 
                st.session_state.criteres_obligatoires, 
                st.session_state.criteres_souhaitables
            )
            
            # Sauvegarde des résultats en session
            if resultat_ia:
                st.session_state.cv_list.append({
                    "nom": file.name, 
                    "contenu": content, 
                    "statut": "À évaluer",
                    "score": resultat_ia.get("score"),             
                    "explication": resultat_ia.get("explication"), 
                    "competences": resultat_ia.get("competences")  
                })

# Zone d'évaluation : Affichage et actions
st.header("3. Évaluation")
if st.session_state.cv_list:
    idx = st.session_state.current_cv_index
    
    # Processus itératif d'évaluation des CVs
    if idx < len(st.session_state.cv_list):
        current_cv = st.session_state.cv_list[idx]
        
        st.subheader(f"CV en cours : {current_cv['nom']}")
        
        # Affichage des métriques et des extractions IA
        col_ia1, col_ia2 = st.columns([1, 3])
        with col_ia1:
            st.metric(label="Score IA", value=f"{current_cv['score']}/100")
        with col_ia2:
            st.info(f"**Explication de l'IA :** {current_cv['explication']}")
            st.write(f"**Compétences extraites :** {', '.join(current_cv['competences'])}")
        
        with st.expander("Voir le contenu du CV", expanded=False):
            st.text(current_cv['contenu'])
            
        st.write("---")
        
        # Boutons d'action pour la validation humaine
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Valider ce profil", use_container_width=True):
                st.session_state.cv_list[idx]['statut'] = "Validé"
                st.session_state.current_cv_index += 1
                st.rerun()
        with col2:
            if st.button("Rejeter ce profil", use_container_width=True):
                st.session_state.cv_list[idx]['statut'] = "Rejeté"
                st.session_state.current_cv_index += 1
                st.rerun()
    # Fin du processus d'évaluation
    else:
        st.success("CV(s) évalué(s) !")
        st.json(st.session_state.cv_list)
else:
    st.info("Veuillez définir vos critères et uploader des fichiers .txt pour commencer.")