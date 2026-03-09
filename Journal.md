# Journal de Développement - Projet 6

## Session 1 — Objectif : Initialiser l'interface Streamlit et l'upload de CVs

- **Prompt :** "Écris-moi le code d'une application Streamlit basique pour mon MVP. Je veux une sidebar pour saisir les 'critères obligatoires' et 'souhaitables', une zone principale pour uploader des fichiers `.txt` (les CVs), et afficher le contenu avec deux boutons 'Valider' et 'Rejeter'."
- **Problème :** Le code généré fonctionnait visuellement, mais à chaque clic sur "Valider" ou "Rejeter", la page se rafraîchissait et je perdais les fichiers uploadés ainsi que les critères saisis.
- **Solution :** J'ai compris que Streamlit ré-exécute tout le script à chaque interaction. J'ai dû modifier le code pour utiliser `st.session_state` afin de sauvegarder les critères et la liste des CVs en mémoire entre chaque clic.
- **Apprentissage :** Avec Streamlit, il faut penser à la gestion de l'état global (`session_state`) dès l'architecture de base, sinon l'interface est inutilisable.

## Session 2 — Objectif : Intégrer l'API Gemini pour l'extraction et le scoring

- **Prompt :** "Écris une fonction Python qui prend le texte d'un CV, les critères, et utilise l'API Gemini pour retourner un JSON contenant les compétences, le score sur 100, et une explication."
- **Problème :** Au début, le LLM était trop "bavard" et renvoyait du texte Markdown autour du JSON (ex: "Voici le résultat : `json ... `"). Cela faisait planter la fonction Python `json.loads()`.
- **Solution :** J'ai utilisé la fonctionnalité "Structured output" de l'API (en forçant `response_mime_type="application/json"` dans la configuration de génération). Cela contraint le modèle à ne renvoyer que du JSON pur.
- **Apprentissage :** Quand on connecte une IA à du code, il ne faut pas faire confiance au prompt seul pour le formatage. Il faut utiliser les contraintes techniques de l'API pour éviter les crashs.

## Session 3 — Objectif : Corriger l'erreur de version du modèle API

- **Prompt :** (Pas de prompt IA, session de débogage d'infrastructure suite à un crash).
- **Problème :** Lors du premier test de connexion à l'API, l'application a planté avec l'erreur `404 models/gemini-1.5-flash is not found`.
- **Solution :** En cherchant l'erreur, j'ai compris que Google avait mis à jour ses modèles sur ce point de terminaison. J'ai mis à jour le code pour instancier la version supportée : `gemini-2.5-flash`.
- **Apprentissage :** Une application IA dépend du cycle de vie des modèles du fournisseur. Il faut surveiller la dépréciation des modèles et éviter de trop coder en dur les versions si possible.
