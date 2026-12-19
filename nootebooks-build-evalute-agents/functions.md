Voici l'objectif de chaque fonction (`def`) présente dans le code du **Lab 2** :

| Fonction (`def`) | Objectif |
| --- | --- |
| `get_events()` | Récupère la liste des événements du campus via l'API backend et retourne un résumé court (nombre d'événements et noms). |
| `get_event_details(event_id)` | Récupère les informations d'un événement précis à partir de son `event_id` et retourne une réponse courte (nom et date). |
| `register_for_event(student_id, event_id, student_name)` | Inscrit un étudiant à un événement donné via une requête POST et retourne `"Registered"` ou le message d'échec. |
| `get_event_participants(event_id)` | Récupère les participants inscrits à un événement et retourne uniquement le nombre total de participants. |
| `ConcisenessEvaluator.__init__(max_words)` | Initialise l'évaluateur personnalisé de concision avec une limite maximale de mots (50 par défaut). |
| `ConcisenessEvaluator.__call__(response, **kwargs)` | Vérifie si la réponse textuelle de l'agent respecte la limite de mots et retourne un score binaire (`0` ou `1`) avec une justification. |
| `evaluate_agent_on_dataset(agent, dataset, label)` | Exécute un agent sur tous les cas d'un jeu de données, calcule les scores (`relevance`, `task_adherence`, `conciseness`) et retourne les résultats détaillés ainsi que les moyennes. |
| `analyze_by_metric(metric_name)` | Affiche une analyse détaillée d'une métrique donnée (`relevance`, `task_adherence` ou `conciseness`) avec statistiques (moyenne, min, max) et détail cas par cas. |
| `get_events_v2()` | Version améliorée de `get_events()` qui retourne une liste détaillée et formatée avec emojis (date, heure, lieu, taux d'inscription). |
| `get_event_details_v2(event_id)` | Version améliorée de `get_event_details()` qui affiche la description, la date, l'heure, le lieu, la capacité et le nombre de places restantes (ou si l'événement est complet). |
| `register_for_event_v2(student_id, event_id, student_name)` | Version améliorée de `register_for_event()` qui retourne une confirmation détaillée incluant la date, l'heure et le lieu de l'événement. |
| `get_event_participants_v2(event_id)` | Version améliorée de `get_event_participants()` qui affiche le nom de l'événement, le nombre d'inscrits et la liste numérotée des participants. |
| `normalize_score(metric, score)` | Convertit les scores sur une échelle commune de `0` à `1` (en ramenant `relevance` de `1-5` vers `0-1`) pour permettre une comparaison visuelle équitable. |
| `autolabel(rects)` | Ajoute l'étiquette numérique de valeur au-dessus de chaque barre dans le graphique Matplotlib. |
| `analyze_case(idx)` | Compare en détail les réponses, scores, justifications et variations en pourcentage entre l'agent **Baseline** et l'agent **Improved** pour un cas de test précis. |