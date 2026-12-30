# Nexus CarClaim AI — Scénarios de test

> Résultats **attendus** pour chaque scénario. Pour lancer le projet, voir le [README](../README.md).

### Scénario 1 : Traitement Standard (Validation Accélérée)
*Objectif : Valider le parcours nominal sans dommage corporel et avec des dégâts superficiels couverts.*

- **Données d'entrée :**
  - **Constat :** Document lisible, collision arrière légère, case blessés cochée "Non".
  - **Photos :** 1 photo montrant un pare-brise fissuré ou un phare/pare-chocs légèrement éraflé.
  - **Observations :** "Choc à basse vitesse dans un bouchon, légères rayures."
  - **Formule :** `confort`.
- **Comportement des Agents :**
  - *Agent Document :* Score > 0.85, lecture certifiée sans besoin de revue.
  - *Agent Vision :* Dommage de gravité `low` ou `medium`.
  - *Agent RAG V2 :* Article 3.1 (Bris de glace) ou 3.4.1 (Collision) identifié avec statut `couvert_probable` et citations certifiées.
- **Résultat attendu :**
  - **Routage :** `standard_processing` (Badge Vert).
  - **Confiance globale :** $\ge 85\%$.
  - **Action :** Dossier orienté vers l'indemnisation automatique sans attente.

---

### Scénario 2 : Revue par un Expert (Alerte Immédiate)
*Objectif : Vérifier le déclenchement des garde-fous de sécurité en présence de blessures ou de dégâts graves.*

- **Données d'entrée :**
  - **Constat :** Case "Blessés, même légers" cochée "Oui" ou mention de douleur aux cervicales.
  - **Photos :** 1 à 3 photos d'un avant déformé (radiateur touché, capot plié).
  - **Observations :** "Collision frontale à 60 km/h, déploiement des airbags."
  - **Formule :** `tous_risques`.
- **Comportement des Agents :**
  - *Agent Document :* Détection formelle de `injuries_reported = Oui`.
  - *Agent Vision :* Gravité classée `high`.
  - *Moteur de règles :* Priorité absolue à la sécurité corporelle et matérielle.
- **Résultat attendu :**
  - **Routage :** `expert_review` (Badge Rouge 🚨).
  - **Motifs :** "Blessés déclarés : expertise médicale et corporelle impérative." et "Gravité visuelle élevée : examen par un expert automobile requis."
  - **Action :** Alerte transmise à l'expert automobile, suspension du traitement automatique.

---

### Scénario 3 : Revue Humaine / Incohérence Spatiale
*Objectif : Évaluer la capacité de contrôle croisé (Late Fusion) à détecter les fraudes et contradictions.*

- **Données d'entrée :**
  - **Constat :** L'assuré déclare un choc sur le pare-chocs arrière.
  - **Photos :** La photo montre une calandre et un pare-chocs avant emboutis.
  - **Observations :** "Accident survenu lors d'une manœuvre."
  - **Formule :** `confort`.
- **Comportement des Agents :**
  - *Agent Document :* `apparent_damage = pare-chocs arrière`.
  - *Agent Vision :* `damage_area = pare-chocs avant`.
  - *Orchestrateur (Cross-check) :* Détection d'une contradiction spatiale directe avant/arrière.
- **Résultat attendu :**
  - **Routage :** `human_review` (Badge Orange ⚠️).
  - **Avertissement :** "Incohérence spatiale : choc arrière déclaré au constat mais dommages avant détectés par la vision."
  - **Action :** Transfert dans la bannette d'un gestionnaire pour contrôle manuel des pièces.

---

### Scénario 4 : Assistant Juridique Interactif (Q&A RAG V2)
*Objectif : Valider les réponses contextuelles certifiées et sans hallucination.*

- **Exemple de question :**
  > "Quel est le délai légal imparti pour envoyer mon constat d'accident à la compagnie ?"
- **Exécution :**
  - Via l'onglet **Assistant Juridique QA** de Streamlit ou via un `POST /qa` direct.
- **Comportement du RAG V2 :**
  - Recherche hybride identifiant l'Article 5.1 (*Procédure et délais de déclaration*).
  - Génération de la réponse ancrée textuellement sur le contrat.
- **Résultat attendu :**
  - Réponse claire indiquant le délai de **5 jours ouvrés** avec citation obligatoire de l'Article 5.1.
  - Zéro citation de numéro d'article imaginaire.
