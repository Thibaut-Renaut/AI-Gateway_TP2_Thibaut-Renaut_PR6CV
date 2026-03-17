# AI-Gateway_TP2_Thibaut-Renaut_PR6CV :

==================================================

# Système de Tri de CV par Intelligence Artificielle

Cette application web permet d'automatiser l'analyse et le tri de CVs en utilisant des modèles de langage (LLM). Elle évalue les profils en fonction de critères métiers précis et intègre un mécanisme d'apprentissage continu basé sur les retours de l'utilisateur.

## Fonctionnalités principales

- **Analyse multicritère :** Évaluation des candidats basée sur des critères obligatoires et souhaitables personnalisables.
- **Apprentissage continu (Few-Shot Learning) :** Le système affine sa notation en temps réel en fonction des profils précédemment validés ou rejetés par le recruteur.
- **Architecture modulaire :** Interface divisée en trois onglets distincts (Configuration, Évaluation, Résultats) pour un flux de travail optimisé.
- **Tableau de bord de synthèse :** Génération d'un rapport final interactif avec colorimétrie dynamique des résultats et extraction des compétences.
- **Tolérance aux pannes :** Gestion intégrée des limites d'appels API (Rate Limiting) empêchant les interruptions de service.

## Prérequis

- Python 3.9 ou supérieur.
- Une clé d'API valide (Google Gemini ou OpenAI, selon la configuration de l'environnement).

## Installation

1.  Cloner le dépôt de l'application :

```bash
    git clone https://github.com/Thibaut-Renaut/AI-Gateway_TP2_Thibaut-Renaut_PR6CV.git
    cd AI-Gateway_TP2_Thibaut-Renaut_PR6CV
```

2.  Créer et activer un environnement virtuel :

```bash
    python -m venv venv
    Sur Windows :  venv\Scripts\activate
    Sur macOS/Linux :  source venv/bin/activate
```

3.  Installer les dépendances requises :

```bash
   pip install -r requirements.txt
```

## Configuration

Créer un fichier nommé .env à la racine du projet. Ajouter la variable d'environnement correspondant à l'API utilisée :

```bash
    GEMINI_API_KEY=votre_cle_api_ici
```

## Utilisation

Démarrer le serveur local Streamlit en exécutant la commande suivante à la racine du projet :

```bash
    streamlit run src/app.py
```

L'application s'ouvrira automatiquement dans le navigateur par défaut (généralement à l'adresse http://localhost:8501).

## Structure du projet

- src/app.py : Point d'entrée principal de l'application et interface utilisateur.
- .streamlit/config.toml : Configuration du thème visuel de l'interface.
- requirements.txt : Liste des dépendances Python (Streamlit, Pandas, SDK IA, etc.).
- JOURNAL.md : Suivi chronologique des décisions techniques et de l'évolution de l'architecture.
