"""
全局队列 / 进度监视节点（仅依赖 ComfyUI 自带 ``server`` 与可选 ``comfy_execution.progress``）。
"""

from __future__ import annotations

import json
from typing import Any


def _serialize_progress_registry() -> dict[str, Any] | None:
    try:
        from comfy_execution.progress import get_progress_state
    except ImportError:
        return None
    try:
        reg = get_progress_state()
        nodes: dict[str, Any] = {}
        raw = getattr(reg, "nodes", None) or {}
        for nid, st in raw.items():
            state = st.get("state")
            state_s = getattr(state, "value", None)
            if state_s is None:
                state_s = str(state)
            nodes[str(nid)] = {
                "state": state_s,
                "value": st.get("value"),
                "max": st.get("max"),
            }
        return {
            "prompt_id": getattr(reg, "prompt_id", ""),
            "nodes": nodes,
        }
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


class VatesGlobalMonitor:
    """通过 ``PromptServer.instance`` 读取队列与进度摘要；任一步失败均降级为 JSON 说明，不抛异常。"""

    @classmethod
    def INPUT_TYPES(cls) -> dict:  # noqa: N802
        return {
            "required": {},
            "optional": {"any_input": ("*",)},
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("status_json",)
    FUNCTION = "execute"
    OUTPUT_NODE = True
    CATEGORY = "Vates/Utils"

    @classmethod
    def IS_CHANGED(cls, any_input=None, **kwargs) -> float:  # noqa: N802, ARG003
        return float("nan")

    def execute(self, any_input=None, **kwargs) -> dict:
        try:
            text = self._build_status_json()
        except Exception as exc:  # noqa: BLE001
            text = json.dumps({"error": str(exc)}, ensure_ascii=False, indent=2)
        return {"ui": {"text": (text,)}, "result": (text,)}

    def _build_status_json(self) -> str:
        from server import PromptServer

        payload: dict[str, Any] = {}
        inst = getattr(PromptServer, "instance", None)
        if inst is None:
            payload["error"] = "PromptServer.instance 不可用（非 ComfyUI 运行环境？）"
            return json.dumps(payload, ensure_ascii=False, indent=2)

        try:
            payload["queue"] = inst.get_queue_info()
        except Exception as exc:  # noqa: BLE001
            payload["queue_error"] = str(exc)

        try:
            payload["last_node_id"] = getattr(inst, "last_node_id", None)
        except Exception as exc:  # noqa: BLE001
            payload["last_node_id_error"] = str(exc)

        try:
            payload["client_id"] = getattr(inst, "client_id", None)
        except Exception as exc:  # noqa: BLE001
            payload["client_id_error"] = str(exc)

        prog = _serialize_progress_registry()
        if prog is not None:
            payload["progress"] = prog

        return json.dumps(payload, indent=2, ensure_ascii=False, default=str)
