import pandas as pd
from datetime import datetime
from pathlib import Path

class DataSaver:
    def __init__(self, csv_file: str):
        self.csv_file = Path(csv_file)
        self.csv_file.parent.mkdir(exist_ok=True)
        self.columns = ["timestamp"]  # dynamic columns add hoil

    def save(self, data: dict):
        data["timestamp"] = datetime.now().isoformat()
        df = pd.DataFrame([data])
        
        if not self.csv_file.exists():
            df.to_csv(self.csv_file, index=False)
        else:
            df.to_csv(self.csv_file, mode='a', header=False, index=False)