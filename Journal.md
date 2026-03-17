# Journal de Développement - Projet de Tri de CV IA

## Session 1 — Initialiser l'interface Streamlit et l'upload

**Ce que je voulais faire :**
Mon premier objectif était de poser les bases visuelles du MVP : une barre latérale pour les critères, une zone d'upload pour les CVs (.txt) et des boutons d'action. Je voulais d'abord m'assurer que l'interface tenait la route avant de brancher l'IA.

**Comment j'ai travaillé avec l'IA :**
J'ai envoyé ce prompt : "Écris-moi le code d'une application Streamlit basique pour mon MVP. Je veux une sidebar pour saisir les 'critères obligatoires' et 'souhaitables', une zone principale pour uploader des fichiers .txt, et afficher le contenu avec deux boutons Valider et Rejeter."

**Ce qui a bloqué ou changé :**
Le code généré fonctionnait visuellement, mais à chaque clic sur "Valider" ou "Rejeter", la page se rafraîchissait et je perdais absolument tout (fichiers uploadés et critères). L'IA n'avait pas anticipé la logique de rechargement de Streamlit. J'ai dû lui demander comment sauvegarder les données entre les clics.

**Ce que j'en retiens :**
Avec Streamlit, il faut penser à la gestion de l'état global (session_state) dès l'architecture de base. Une interface qui a l'air de fonctionner visuellement peut être totalement inutilisable techniquement.

**Remarques libres :**
Au début, j'ai trouvé Streamlit très frustrant à cause de ces rechargements constants. Je ne suis pas sûr que ce framework soit idéal pour de très grosses applications métiers complexes, mais pour un prototype rapide, c'est pas mal.

---

## Session 2 — Intégrer l'API Gemini pour l'extraction et le scoring

**Ce que je voulais faire :**
Connecter la logique métier. Je voulais envoyer le texte du CV et les critères à Gemini, et récupérer une note chiffrée et une liste de compétences pour pouvoir les exploiter dans le code.

**Comment j'ai travaillé avec l'IA :**
Prompt envoyé : "Écris une fonction Python qui prend le texte d'un CV, les critères, et utilise l'API Gemini pour retourner un JSON contenant les compétences, le score sur 100, et une explication."

**Ce qui a bloqué ou changé :**
Le LLM était trop verbeux, et la fonction Python json.loads() plantait systématiquement. J'ai dû chercher comment brider le modèle, et j'ai utilisé response_mime_type="application/json" dans la configuration de l'API.

**Ce que j'en retiens :**
On ne peut pas faire confiance au prompt seul pour le formatage d'une réponse IA quand on veut l'intégrer dans un pipeline logiciel. Il faut utiliser les contraintes de l'API pour éviter les crashs d'application.

---

## Session 3 — Crash d'infrastructure et versioning des modèles

**Ce que je voulais faire :**
Faire mes premiers vrais tests de requêtes après avoir structuré le JSON pour vérifier que la notation était cohérente.

**Comment j'ai travaillé avec l'IA :**
Je n'ai pas utilisé l'IA pour générer du code ici, mais plutôt comme assistant de débogage pour comprendre une erreur serveur que je n'arrivais pas à résoudre seul.

**Ce qui a bloqué ou changé :**
Dès le premier test, l'application a planté avec une erreur réseau : 404 models/gemini-1.5-flash is not found. Après recherche avec l'IA, enfaite Google avait déprécié ce modèle sur ce point de terminaison spécifique. J'ai dû mettre à jour le code pour instancier une version supportée (gemini-2.5-flash).

**Ce que j'en retiens :**
Le code peut casser du jour au lendemain si le modèle est déprécié.

**Remarques libres :**
Je pense ducoup qu'il faut bien isoler l'appel à l'API dans une fonction séparée. Si demain Google ferme ce modèle, je n'ai qu'une seule ligne à changer sans toucher à toute mon interface Streamlit.

---

## Session 4 — Refonte UX/UI et intégration du Few-Shot Learning

**Ce que je voulais faire :**
Mon MVP "tournait", mais l'interface était un long bloc difficile à scroller. De plus, je voulais que l'IA apprenne de mes choix (Valider/Rejeter) pour justifier la mention "IA" du projet. J'ai donc décidé de diviser l'app en onglets et d'injecter l'historique dans le prompt.

**Comment j'ai travaillé avec l'IA :**
J'ai demandé à l'IA de restructurer mon interface en 3 onglets (Configuration, Évaluation, Résultats) avec st.tabs et d'ajouter un dashboard final utilisant la bibliothèque pandas. Pour l'apprentissage, j'ai demandé d'injecter les CVs validés/rejetés dans le prompt avant l'évaluation du candidat courant.

**Ce qui a bloqué ou changé :**
Un nouveau bug est apparu : si je cliquais sur "Uploader" sans avoir rempli les critères, l'IA évaluait le CV sur du vide et donnait des résultats débiles. J'ai dû implémenter une sécurité (désactiver le bouton d'upload tant que le champ critère est vide).

**Ce que j'en retiens :**
L'approche "Few-Shot Learning" à la volée fonctionne étonnamment bien. J'ai pu constater que le score d'un candidat variait en fonction de mes rejets précédents. J'ai aussi appris à faire de la "programmation défensive" côté UI.

---

## Session 5 — La gestion des quotas API

**Ce que je voulais faire :**
Je voulais tester l'application en conditions réelles en évaluant 10 CVs à la suite rapidement pour voir comment le dashboard final se comportait.

**Comment j'ai travaillé avec l'IA :**
J'ai utilisé l'IA pour générer 10 CVs factices très variés pour stress-tester mon prompt et le système de scoring.

**Ce qui a bloqué ou changé :**
J'ai enchaîné les erreurs d'API : d'abord une Erreur 429 (limite de 5 requêtes/minute), puis une erreur de quota journalier, et enfin une limit: 0 liée à la validation de la facturation Google Cloud en Europe.
Face à cela, j'ai d'abord mis en place un chronomètre dans session_state qui compte les requêtes et bloque l'interface avec un compte à rebours visuel si j'atteins la limite des 60 secondes, mais après j'ai eu affaire a une limite journalière, mais j'ai pu me débrouiller pour avoir 300€ gratuit avec gemini 2.5, donc c'est réglé.

**Ce que j'en retiens :**
Consommer des APIs externes gratuites implique de gérer le Rate Limiting directement dans son code. Je pense que application ne doit pas crasher face à une limite fournisseur, elle doit mettre l'expérience utilisateur en pause proprement (j'ai pensé à faire passer ça comme une limite de la version gratuite de mon app, et utiliser un modèle payant pour la version payante).

**Remarques libres :**
J'ai failli abandonner Gemini pour passer sur OpenAI (gpt-4o-mini) à cause de ces blocages Google. J'ai d'ailleurs préparé le code de bascule, mais j'ai préféré garder mon architecture initiale et coder le contournement du quota. Ça a rendu le projet plus "résilient", même si au final j'ai trouvé une solution.

---

## Session 6 — Finitions visuelles

**Ce que je voulais faire :**
Rendre l'application plus propre visuellement (couleurs métiers, tableau colorisé).

**Ce qui a bloqué ou changé :**
J'ai voulu faire un tableau dynamique avec st.column_config, mais changer la couleur des textes conditionnellement (vert pour Validé, rouge pour Rejeté) n'était pas natif et entrait en conflit avec les barres de progression. J'ai dû contourner le problème en stylisant un DataFrame Pandas avec la méthode .style.map() combiné aux éléments natifs de Streamlit.

**Ce que j'en retiens :**
Le design dans Streamlit est assez rigide. J'ai dû créer un fichier .streamlit/config.toml pour modifier les couleurs globales du fond et des boutons proprement, au lieu de bidouiller du CSS dans le code Python.

**Remarques libres :**
Le projet est terminé. Si j'avais eu plus de temps, j'aurais plutôt mis en place un serveur MCP (Model Context Protocol) pour exposer ma logique métier via des routes API. L'objectif aurait été de rendre mon système d'évaluation LLM accessible de manière headless, pour qu'un autre serveur ou service applicatif puisse l'utiliser directement sans être obligé de passer par l'interface graphique Streamlit.
