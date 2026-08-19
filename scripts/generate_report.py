#!/usr/bin/env python3
import os
import json
import datetime
import urllib.request
import urllib.error


ES_HOST = os.getenv("ELASTICSEARCH_HOST", "http://elasticsearch:9200")
INDEX = "tpe-benin-logs"
REPORT_DIR = "/app/reports"


def es_request(path, body=None, method="GET"):
    """
    Appel HTTP basique à Elasticsearch, sans dépendance externe (requests).
    """
    url = ES_HOST.rstrip("/") + path
    headers = {"Content-Type": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(f"[ERREUR] HTTP {e.code} pour {url}")
        print(e.read().decode("utf-8", errors="ignore"))
        raise
    except urllib.error.URLError as e:
        print(f"[ERREUR] Impossible de joindre Elasticsearch à {url}")
        print(e)
        raise


def get_total_count():
    body = {"query": {"match_all": {}}}
    resp = es_request(f"/{INDEX}/_count", body=body, method="POST")
    return resp.get("count", 0)


def get_aggregations():
    body = {
        "size": 0,
        "query": {"match_all": {}},
        "aggs": {
            "by_status": {"terms": {"field": "status", "size": 10}},
            "by_fraud_type": {"terms": {"field": "fraud_type", "size": 20}},
            "by_zone": {
                "terms": {"field": "zone", "size": 10},
                "aggs": {
                    "total_amount": {"sum": {"field": "amount"}},
                    "avg_amount": {"avg": {"field": "amount"}},
                },
            },
            "avg_fraud_score": {"avg": {"field": "fraud_score"}},
        },
    }
    resp = es_request(f"/{INDEX}/_search", body=body, method="POST")
    return resp.get("aggregations", {})


def format_percent(value, total):
    if not total:
        return "0.0 %"
    return f"{(100.0 * value / total):.1f} %"


def build_markdown_report(total, aggs):
    now = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

    by_status = aggs.get("by_status", {}).get("buckets", [])
    by_fraud = aggs.get("by_fraud_type", {}).get("buckets", [])
    by_zone = aggs.get("by_zone", {}).get("buckets", [])
    avg_fraud_score = aggs.get("avg_fraud_score", {}).get("value", None)

    lines = []
    lines.append(f"# Rapport d’audit automatique des transactions TPE")
    lines.append("")
    lines.append(f"- Généré le : **{now}**")
    lines.append(f"- Index analysé : **{INDEX}**")
    lines.append(f"- Nombre total de transactions : **{total}**")
    if avg_fraud_score is not None:
        lines.append(f"- Score de fraude moyen : **{avg_fraud_score:.3f}**")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 1. Répartition par statut (APPROVED / DECLINED)")
    lines.append("")
    lines.append("| Statut   | Volume | Part |")
    lines.append("|----------|--------|------|")
    for b in by_status:
        key = b.get("key_as_string", b.get("key", ""))
        doc_count = b.get("doc_count", 0)
        lines.append(
            f"| {key} | {doc_count} | {format_percent(doc_count, total)} |"
        )
    lines.append("")

    lines.append("## 2. Répartition par type de fraude (`fraud_type`)")
    lines.append("")
    lines.append("> `fraud_type = Aucune` correspond aux transactions normales.")
    lines.append("")
    lines.append("| Type de fraude        | Volume | Part |")
    lines.append("|-----------------------|--------|------|")
    for b in by_fraud:
        key = b.get("key_as_string", b.get("key", ""))
        doc_count = b.get("doc_count", 0)
        lines.append(
            f"| {key} | {doc_count} | {format_percent(doc_count, total)} |"
        )
    lines.append("")

    lines.append("## 3. Transactions par zone géographique")
    lines.append("")
    lines.append(
        "| Zone        | Volume | Montant total (FCFA) | Montant moyen (FCFA) | Part |"
    )
    lines.append(
        "|-------------|--------|----------------------|----------------------|------|"
    )
    for b in by_zone:
        key = b.get("key_as_string", b.get("key", ""))
        doc_count = b.get("doc_count", 0)
        sum_amount = b.get("total_amount", {}).get("value", 0.0)
        avg_amount = b.get("avg_amount", {}).get("value", 0.0)
        lines.append(
            f"| {key} | {doc_count} | {sum_amount:,.0f} | {avg_amount:,.0f} | {format_percent(doc_count, total)} |"
        )
    lines.append("")

    lines.append("## 4. Commentaires automatiques (brefs)")
    lines.append("")
    # Quelques commentaires simples à partir des agrégats
    if by_zone:
        top_zone = max(by_zone, key=lambda b: b.get("doc_count", 0))
        z_name = top_zone.get("key_as_string", top_zone.get("key", ""))
        z_count = top_zone.get("doc_count", 0)
        lines.append(
            f"- La zone la plus active est **{z_name}** avec **{z_count}** transactions "
            f"({format_percent(z_count, total)} du volume)."
        )

    if by_fraud:
        fraudy = [b for b in by_fraud if b.get("key") != "Aucune"]
        if fraudy:
            top_fraud = max(fraudy, key=lambda b: b.get("doc_count", 0))
            f_name = top_fraud.get("key_as_string", top_fraud.get("key", ""))
            f_count = top_fraud.get("doc_count", 0)
            lines.append(
                f"- Le type de fraude le plus fréquent est **{f_name}** "
                f"avec **{f_count}** occurrences."
            )

    if avg_fraud_score is not None:
        lines.append(
            f"- Le score de fraude moyen est **{avg_fraud_score:.3f}**, "
            f"ce qui donne un aperçu global du risque sur le flux simulé."
        )

    lines.append("")
    lines.append(
        "_Ce rapport est généré automatiquement à partir de l’index `tpe-benin-logs` dans Elasticsearch._"
    )

    return "\n".join(lines)


def main():
    print(f"[INFO] Connexion à Elasticsearch : {ES_HOST}")
    print(f"[INFO] Index : {INDEX}")

    # Vérifier qu'Elasticsearch répond
    es_info = es_request("/")
    print(f"[INFO] Elasticsearch info : {es_info.get('version', {})}")

    total = get_total_count()
    if total == 0:
        print("[AVERTISSEMENT] Aucun document dans l’index, rapport vide.")
    aggs = get_aggregations()

    md = build_markdown_report(total, aggs)

    os.makedirs(REPORT_DIR, exist_ok=True)
    out_path = os.path.join(REPORT_DIR, "rapport_audit_tpe.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(md)

    print(f"[OK] Rapport généré : {out_path}")


if __name__ == "__main__":
    main()
