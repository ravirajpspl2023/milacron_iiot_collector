import pandas as pd
from datetime import datetime
from pathlib import Path


class DataSaver:
    def __init__(self, csv_file: str):
        self.csv_file = Path(csv_file)
        self.csv_file.parent.mkdir(parents=True, exist_ok=True)
        self.columns = ["timestamp", "tag", "value", "description"]

    def save(self, data: dict):
        """
        Expects a dict with at least:
            tag, value
        Optional:
            timestamp  (ISO string or datetime) – if missing, current time is used
            description
        """
        if not isinstance(data, dict):
            raise TypeError(
                "DataSaver.save() expects a single dict argument, "
                "e.g. save({'tag': ..., 'value': ..., 'timestamp': ..., 'description': ...})"
            )

        row = {
            "timestamp": data.get("timestamp") or datetime.utcnow().isoformat(),
            "tag": data.get("tag", ""),
            "value": data.get("value"),
            "description": data.get("description", ""),
        }

        # Convert datetime objects to ISO string if needed
        if hasattr(row["timestamp"], "isoformat"):
            row["timestamp"] = row["timestamp"].isoformat()

        df = pd.DataFrame([row], columns=self.columns)

        if not self.csv_file.exists():
            df.to_csv(self.csv_file, index=False)
        else:
            df.to_csv(self.csv_file, mode="a", header=False, index=False)
