import json
import logging
import time
from opcua import Client

from data_saver import DataSaver
from sub_handler import SubHandler

logger = logging.getLogger(__name__)
# Suppress verbose internal python-opcua protocol logs
logging.getLogger("opcua").setLevel(logging.WARNING)


class MilacronOPCUAClient:
    def __init__(self, config_path: str = "config.json"):
        with open(config_path, "r", encoding="utf-8") as f:
            self.config = json.load(f)

        self.url = self.config["opcua_url"]
        self.publish_interval = self.config.get("publish_interval_ms", 500)
        self.tags = self.config.get("tags", {})  # {"PrsInj1": "ns=6;s=::pgTrendDat:TrendDataDisPrsInj1", ...}

        self.client = Client(self.url)
        self.data_saver = DataSaver(self.config)
        self.subscription = None
        self.handles = []

    def _build_tag_map(self) -> dict:
        """Return {node_id_str: tag_name} so SubHandler never calls get_browse_name()."""
        if isinstance(self.tags, dict):
            return {node_id: name for name, node_id in self.tags.items()}
        # Fallback if config.json stores tags as a list of {"name": ..., "node_id": ...}
        return {item["node_id"]: item["name"] for item in self.tags}

    def connect(self):
        self.client.connect()
        logger.info("✅ Connected to %s", self.url)

    def subscribe(self):
        tag_map = self._build_tag_map()
        handler = SubHandler(tag_map=tag_map, data_saver=self.data_saver)
        self.subscription = self.client.create_subscription(self.publish_interval, handler)

        for node_id, tag_name in tag_map.items():
            try:
                node = self.client.get_node(node_id)
                handle = self.subscription.subscribe_data_change(node)
                self.handles.append(handle)
                logger.info("📡 Subscribed: %s (%s)", tag_name, node_id)
            except Exception:
                logger.exception("❌ Failed to subscribe: %s (%s)", tag_name, node_id)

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