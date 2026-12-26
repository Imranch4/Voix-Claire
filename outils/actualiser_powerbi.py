"""Recharge les données du rapport ouvert dans Power BI Desktop.

    python src/rapport.py && python outils/actualiser_powerbi.py

Le mot de passe de la base reste dans Power BI : il a été saisi une fois à la main.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from client_powerbi import PowerBI   # noqa: E402


def main() -> None:
    pbi = PowerBI()
    try:
        ports = re.findall(r'"port"\s*:\s*(\d+)[^{]*?"parentWindowTitle"\s*:\s*"Voix Claire', pbi.outil("connection_operations", operation="ListLocalInstances"))
        if not ports:
            raise SystemExit("Ouvre d'abord powerbi/Voix Claire.pbip dans Power BI Desktop.")
        pbi.outil("connection_operations", operation="Connect", dataSource=f"localhost:{ports[0]}")
        pbi.outil("model_operations", operation="RefreshWithXMLA", refreshType="Full")
        for t in json.loads(pbi.outil("partition_operations", operation="List"))["data"]:
            print(t["tableName"], t["partitions"][0]["state"])
    finally:
        pbi.fermer()


if __name__ == "__main__":
    main()
