# Démonstrateur de supervision et de détection de fraude TPE — Bénin

Ce projet de mémoire propose un environnement de démonstration pour simuler, centraliser et analyser des transactions de terminaux de paiement électronique (TPE). Il s’appuie sur une chaîne **Elasticsearch / Logstash / Kibana (ELK)** et reproduit des scénarios inspirés du contexte béninois et du réseau GIM-UEMOA.

> Les données produites par ce projet sont entièrement synthétiques. Elles ne représentent ni transactions ni cartes réelles et ne doivent pas servir à prendre des décisions de fraude en production.

## Objectifs

- Simuler un flux continu de transactions TPE dans les zones de Cotonou, Porto-Novo et Parakou ;
- Faire transiter les événements par Logstash avant leur indexation dans Elasticsearch ;
- Visualiser et explorer les données dans Kibana ;
- Mettre en évidence plusieurs indicateurs de risque et scénarios de fraude ;
- Produire un rapport d’audit automatique à partir des données indexées.

## Architecture

```text
Générateur de transactions
          |
          | HTTP / JSON (port interne 5000)
          v
       Logstash
          |
          v
 Elasticsearch <------ Générateur de rapports Python
          |
          v
        Kibana
```

| Composant | Rôle |
|---|---|
| `log-generator` | Produit une transaction synthétique environ toutes les 1,5 secondes. |
| `logstash` | Reçoit le JSON via HTTP et l’envoie vers Elasticsearch. |
| `elasticsearch` | Stocke les événements dans l’index `tpe-benin-logs`. |
| `kibana` | Fournit l’interface de recherche et de tableaux de bord. |
| `report-generator` | Conteneur Python qui exécute le script de génération de rapport à la demande. |

## Prérequis

- Docker Desktop avec Docker Compose ;
- Au minimum 4 Go de mémoire disponibles pour Docker (Elasticsearch est configuré avec 512 Mo de heap) ;
- Git, pour versionner le projet.

## Démarrage rapide

Depuis la racine du projet :

```bash
docker compose up -d
```

Vérifiez l’état des services :

```bash
docker compose ps
```

Suivez les transactions simulées :

```bash
docker compose logs -f log-generator
```

Les interfaces sont accessibles aux adresses suivantes :

- Elasticsearch : `http://localhost:9200`
- Kibana : `http://localhost:5601`
- Entrée HTTP Logstash : `http://localhost:5000`

Le démarrage d’Elasticsearch peut prendre quelques instants. Le générateur attend automatiquement que le cluster soit disponible avant de commencer à transmettre les données.

## Utilisation de Kibana

1. Ouvrez `http://localhost:5601`.
2. Créez une *Data View* portant sur `tpe-benin-logs`.
3. Sélectionnez le champ temporel `@timestamp`.
4. Explorez les événements dans **Discover** ou créez des visualisations dans **Dashboard**.

Exemples d’analyses utiles :

- part des transactions `APPROVED` et `DECLINED` ;
- volume d’événements par `zone` et `tpe_id` ;
- répartition par `fraud_type` ;
- moyenne de `fraud_score` par zone ou par commerçant ;
- filtrage sur les codes erreur `51`, `59`, `61` et `106`.

## Modèle d’événement

Chaque transaction indexée contient notamment :

| Champ | Description |
|---|---|
| `@timestamp` | Date et heure UTC de l’événement. |
| `transaction_id` | Identifiant synthétique de transaction. |
| `mid`, `tid`, `tpe_id` | Identifiants commerçant et terminal. |
| `amount` | Montant de la transaction, en FCFA. |
| `merchant_name`, `merchant_type` | Informations synthétiques sur le point de vente. |
| `zone`, `bank` | Zone géographique et banque associée. |
| `status`, `error_code`, `error_message` | Résultat de la transaction. |
| `fraud_type`, `fraud_score`, `risk_reason` | Indicateurs de fraude simulés. |
| `pin_attempts`, `daily_card_usage`, `revenue_ratio`, `hour` | Variables utilisées pour enrichir les scénarios. |

Le numéro de carte est volontairement masqué ou synthétique : aucune donnée de carte réelle n’est générée.

## Scénarios de fraude simulés

Environ 70 % des transactions sont approuvées. Les autres cas sont déclinés et peuvent correspondre aux scénarios suivants :

- `PIN_erroné` : dépassement du nombre d’essais PIN ;
- `Carte_excessive` : utilisation répétée d’une même carte ;
- `CA_anormal_KYCC` : chiffre d’affaires incompatible avec l’activité déclarée ;
- `Montant_suspect` : montant très supérieur à la moyenne attendue ;
- `Carte_blacklistée_GIM` : carte synthétique signalée comme blacklistée ;
- `Horaire_suspect` : transaction à montant élevé exécutée de nuit.

Les codes de réponse utilisés pour les simulations comprennent `00` (approuvée), `51` (ne pas honorer), `59` (fraude suspectée), `61` (montant dépassé) et `106` (PIN dépassé).

## Générer un rapport d’audit

Après avoir laissé le générateur produire quelques transactions, exécutez :

```bash
docker compose exec report-generator python scripts/generate_report.py
```

Le script interroge Elasticsearch, calcule des agrégations par statut, type de fraude et zone, puis remplace le fichier :

```text
reports/rapport_audit_tpe.md
```

Les rapports inclus dans `reports/` sont des exemples de résultats pouvant alimenter le mémoire.

## Organisation du dépôt

```text
.
├── docker-compose.yml              # Infrastructure et simulateur
├── pipeline/
│   └── pipeline.conf               # Entrée HTTP et sortie Elasticsearch Logstash
├── scripts/
│   └── generate_report.py          # Génération du rapport Markdown
├── reports/                        # Rapports d’audit produits/exemples
└── .gitignore                      # Fichiers locaux à ne pas versionner
```

## Arrêt et réinitialisation

Pour arrêter les conteneurs :

```bash
docker compose down
```

Pour supprimer également les volumes Docker et repartir avec un index vide :

```bash
docker compose down -v
```

Cette dernière commande supprime les données Elasticsearch et Kibana locales. Les fichiers de ce dépôt, dont les rapports, ne sont pas supprimés.

## Limites et pistes d’amélioration

Ce démonstrateur est destiné à l’expérimentation académique. Pour une utilisation plus réaliste, il serait pertinent d’ajouter l’authentification et TLS sur la pile ELK, une persistance et une rotation de journaux adaptées, des règles de détection configurables, des alertes, et une évaluation des performances avec des jeux de données anonymisés.
