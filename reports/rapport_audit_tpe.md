# Rapport d’audit automatique des transactions TPE

- Généré le : **2025-12-09 11:14:32 UTC**
- Index analysé : **tpe-benin-logs**
- Nombre total de transactions : **13619**
- Score de fraude moyen : **0.319**

---

## 1. Répartition par statut (APPROVED / DECLINED)

| Statut   | Volume | Part |
|----------|--------|------|
| APPROVED | 9562 | 70.2 % |
| DECLINED | 4057 | 29.8 % |

## 2. Répartition par type de fraude (`fraud_type`)

> `fraud_type = Aucune` correspond aux transactions normales.

| Type de fraude        | Volume | Part |
|-----------------------|--------|------|
| Aucune | 9562 | 70.2 % |
| CA_anormal_KYCC | 688 | 5.1 % |
| Carte_blacklistée_GIM | 685 | 5.0 % |
| Montant_suspect | 684 | 5.0 % |
| Horaire_suspect | 681 | 5.0 % |
| PIN_erroné | 669 | 4.9 % |
| Carte_excessive | 650 | 4.8 % |

## 3. Transactions par zone géographique

| Zone        | Volume | Montant total (FCFA) | Montant moyen (FCFA) | Part |
|-------------|--------|----------------------|----------------------|------|
| Cotonou | 8206 | 833,840,347 | 101,613 | 60.3 % |
| Porto-Novo | 4046 | 396,092,634 | 97,897 | 29.7 % |
| Parakou | 1367 | 157,369,923 | 115,121 | 10.0 % |

## 4. Commentaires automatiques (brefs)

- La zone la plus active est **Cotonou** avec **8206** transactions (60.3 % du volume).
- Le type de fraude le plus fréquent est **CA_anormal_KYCC** avec **688** occurrences.
- Le score de fraude moyen est **0.319**, ce qui donne un aperçu global du risque sur le flux simulé.

_Ce rapport est généré automatiquement à partir de l’index `tpe-benin-logs` dans Elasticsearch._