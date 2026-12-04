import json
import logging
from pathlib import Path
from logger_config import setup_logger
from opcua_client import MilacronOPCUAClient

def load_config():
    with open("config.json", "r", encoding="utf-8") as f:
        return json.load(f)

if __name__ == "__main__":
    logger = setup_logger()
    logger.info("=== MILACRON IIoT OPC-UA Collector Started ===")
    
    config = load_config()
    collector = MilacronOPCUAClient(config_path="config.json")
    collector.start()