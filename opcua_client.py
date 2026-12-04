import json
import logging
import time
from opcua import Client

from data_saver import DataSaver
from sub_handler import SubHandler

logger = logging.getLogger(__name__)
logging.getLogger("opcua").setLevel(logging.WARNING)


class MilacronOPCUAClient:
    def __init__(self, config_path: str = "config.json"):
        with open(config_path, "r", encoding="utf-8") as f:
            self.config = json.load(f)

        self.url = self.config["server_url"]
        self.subscription_interval = self.config.get("subscription_interval_ms", 500)
        self.csv_file = self.config.get("csv_file", "data/machine_data.csv")
        self.nodes = self.config.get("nodes", [])

        self.client = Client(self.url)
        self.data_saver = DataSaver(self.csv_file)
        self.subscription = None
        self.handles = []

    def _build_node_map(self) -> dict:
        """Map node_id -> metadata dict so SubHandler never queries the server."""
        return {
            item["node_id"]: {
                "name": item["name"],
                "desc": item.get("desc", ""),
            }
            for item in self.nodes
        }

    def connect(self):
        self.client.connect()
        logger.info("✅ Connected to %s", self.url)

    def subscribe(self):
        node_map = self._build_node_map()
        handler = SubHandler(node_map=node_map, data_saver=self.data_saver)
        self.subscription = self.client.create_subscription(
            self.subscription_interval, handler
        )

        for item in self.nodes:
            node_id = item["node_id"]
            name = item["name"]
            try:
                node = self.client.get_node(node_id)
                handle = self.subscription.subscribe_data_change(node)
                self.handles.append(handle)
                logger.info("📡 Subscribed: %s (%s)", name, node_id)
            except Exception:
                logger.exception("❌ Failed to subscribe: %s (%s)", name, node_id)

    def start(self):
        logger.info("=== MILACRON IIoT OPC-UA Collector Started ===")
        try:
            self.connect()
            self.subscribe()
            logger.info("🚀 Subscription started. Press Ctrl+C to stop.")

            while True:
                time.sleep(1)

        except KeyboardInterrupt:
            logger.info("⛔ Stopping collector...")
        except Exception:
            logger.exception("Unexpected error in OPC-UA collector")
        finally:
            self.stop()

    def stop(self):
        try:
            if self.subscription and self.handles:
                self.subscription.unsubscribe(self.handles)
                self.subscription.delete()
        except Exception:
            logger.warning("Cleanup warning while deleting subscription", exc_info=True)
        finally:
            try:
                self.client.disconnect()
                logger.info("Disconnected from %s", self.url)
            except Exception:
                pass