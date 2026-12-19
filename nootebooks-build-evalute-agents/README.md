# Construire des agents IA pilotés par l'évaluation

Un atelier pratique pour apprendre à développer systématiquement des agents IA avec les méthodologies pilotées par l'évaluation, en utilisant **Microsoft Agents Framework** et **Azure AI Evaluation SDK**.

## Vue d'ensemble

Cet atelier explique comment créer des agents IA prêts pour la production, capables de gérer des tâches réelles au-delà du simple dialogue.

En prenant comme exemple un système de gestion des événements du campus, vous apprendrez à créer des agents dotés de plusieurs outils, à évaluer leurs performances de manière systématique et à les améliorer à partir de métriques.

## Structure de l'atelier

### Lab 0 : Configuration de l'environnement

- Installer Microsoft Agents Framework
- Configurer GitHub Models pour accéder gratuitement aux modèles de langage
- Déployer l'API backend fictive avec ngrok
- Tester l'installation complète

### Lab 1 : Construction de l'agent

Construisez un agent de gestion des événements du campus avec quatre outils :

- **Parcourir les événements** - Lister tous les événements disponibles sur le campus
- **Obtenir les détails** - Récupérer les informations d'un événement
- **Inscrire les étudiants** - Inscrire des participants aux événements
- **Voir les participants** - Vérifier les personnes inscrites

**Concepts clés :**

- Définition des outils avec des annotations de type et des schémas générés automatiquement
- Création d'agents avec Microsoft Agents Framework
- Conversations à plusieurs tours avec gestion des fils
- Combinaison des opérations de lecture et d'écriture

### Lab 2 : Évaluation et amélioration

Évaluez et améliorez systématiquement les performances de l'agent :

- Créer des jeux de données de test structurés
- Utiliser les évaluateurs Azure AI (pertinence et conformité aux tâches)
- Créer des évaluateurs personnalisés basés sur du code (concision)
- Mesurer les performances de référence
- Apporter des améliorations à partir des problèmes identifiés
- Quantifier les progrès

**Processus d'évaluation :**

1. Créer les tests (jeu de données d'évaluation)
2. Mesurer la référence (performance actuelle)
3. Améliorer (corriger les problèmes identifiés)
4. Mesurer à nouveau (vérifier les progrès)

## Structure du projet

```text
├── backend/
│   └── mock_backend.py       # Backend FastAPI avec les API d'événements, de salles et de notifications
├── labs/
│   ├── Lab0_Setup.ipynb      # Configuration de l'environnement
│   ├── Lab1_Building_Agent.ipynb  # Développement de l'agent
│   ├── Lab2_Evaluation.ipynb # Évaluation et amélioration
│   └── utils.py              # Fonctions utilitaires pour la génération de schémas et le traçage
└── README.md
```

## Prérequis

- Python 3.8+
- Compte GitHub (pour l'offre gratuite de GitHub Models)
- Compte ngrok (pour exposer le backend local)
- Google Colab (recommandé) ou environnement Jupyter local

## Démarrage rapide

1. **Clonez le dépôt**

   ```bash
   git clone https://github.com/tezansahu/building-eval-driven-ai-agents.git
   cd building-eval-driven-ai-agents
   ```

2. **Ouvrez Lab 0 dans Google Colab** et suivez les instructions de configuration

3. **Effectuez les Labs 1 et 2** dans l'ordre

## Technologies principales

- **[Microsoft Agents Framework](https://github.com/microsoft/agent-framework)** - Orchestration d'agents de haut niveau
- **[Azure AI Evaluation SDK](https://learn.microsoft.com/en-us/azure/ai-studio/how-to/develop/evaluate-sdk)** - Évaluation systématique des agents
- **[GitHub Models](https://github.com/marketplace/models)** - Accès gratuit aux modèles de langage (GPT-4o-mini)
- **FastAPI** - API backend fictive
- **ngrok** - URL publique pour le backend

## Résultats d'apprentissage

À la fin de cet atelier, vous serez capable de :

- ✅ Construire des agents avec plusieurs outils (opérations GET et POST)
- ✅ Générer automatiquement les schémas des outils à partir de fonctions annotées
- ✅ Gérer des conversations à plusieurs tours avec des fils
- ✅ Créer des jeux de données d'évaluation pour tester les agents
- ✅ Utiliser les évaluateurs Azure AI et créer des évaluateurs personnalisés
- ✅ Mesurer et quantifier les améliorations des agents
- ✅ Appliquer le développement piloté par l'évaluation aux agents IA

## Pour aller plus loin

Le backend fictif propose également des points d'accès pour :

- **Gestion des salles** - Vérifier les disponibilités et réserver des salles
- **Notifications** - Envoyer des annonces aux participants

Essayez de créer des agents pour ces domaines en utilisant les mêmes méthodes !

## Licence

MIT

## Auteur

**Tezan Sahu** - Supports de l'atelier de développement pratique d'agents IA

## Atelier

"Au-delà du dialogue - Construire des agents IA pilotés par l'évaluation"

