from .monitor_node import VatesGlobalMonitor

NODE_CLASS_MAPPINGS = {
    "VatesGlobalMonitor": VatesGlobalMonitor,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "VatesGlobalMonitor": "Vates · Global Monitor",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
