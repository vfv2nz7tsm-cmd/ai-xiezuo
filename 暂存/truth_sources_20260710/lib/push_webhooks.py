"""日报推送 webhook 读取：仅 secure 环境文件或进程环境变量，无硬编码 fallback。"""
from __future__ import annotations

import os

from lib.runtime_truth import base_dir


class PushWebhookConfigError(RuntimeError):
    pass


def _parse_env_file(path: str) -> dict[str, str]:
    out: dict[str, str] = {}
    if not os.path.isfile(path):
        return out
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            out[key.strip()] = value.strip().strip("'\"")
    return out


def load_daily_push_webhooks(*, required: bool = True) -> tuple[str, str]:
    """
    返回 (wechat_webhook, feishu_webhook)。
    required=True 时任一缺失则抛 PushWebhookConfigError。
    """
    root = base_dir()
    file_vals = _parse_env_file(os.path.join(root, "secure", "push_webhooks.env"))
    wechat = (
        os.environ.get("JINGRUI_WECHAT_WEBHOOK", "").strip()
        or file_vals.get("WECHAT_WEBHOOK", "").strip()
        or file_vals.get("JINGRUI_WECHAT_WEBHOOK", "").strip()
    )
    feishu = (
        os.environ.get("JINGRUI_FEISHU_WEBHOOK", "").strip()
        or file_vals.get("FEISHU_WEBHOOK", "").strip()
        or file_vals.get("JINGRUI_FEISHU_WEBHOOK", "").strip()
    )
    if required and (not wechat or not feishu):
        raise PushWebhookConfigError(
            "推送 webhook 未配置：请在 secure/push_webhooks.env 或环境变量设置 "
            "JINGRUI_WECHAT_WEBHOOK / JINGRUI_FEISHU_WEBHOOK"
        )
    return wechat, feishu
