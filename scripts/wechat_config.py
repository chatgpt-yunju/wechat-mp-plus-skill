"""
微信公众号配置管理模块
"""
import os
import json
from pathlib import Path


class WeChatConfig:
    """管理微信公众号的配置信息"""

    def __init__(self, appid: str = "", app_secret: str = ""):
        self.appid = appid
        self.app_secret = app_secret
        self._config_file = Path.home() / ".wechat_mp_plus" / "config.json"

    def save(self):
        """保存配置到本地文件（仅 AppID，不存 AppSecret）"""
        config_dir = self._config_file.parent
        config_dir.mkdir(parents=True, exist_ok=True)
        data = {"appid": self.appid}
        self._config_file.write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        os.chmod(self._config_file, 0o600)

    def load(self):
        """从本地文件加载配置"""
        if self._config_file.exists():
            data = json.loads(self._config_file.read_text(encoding="utf-8"))
            if not self.appid:
                self.appid = data.get("appid", "")
        return self

    @staticmethod
    def validate_title(title: str) -> bool:
        """验证标题长度（UTF-8 编码不超过 64 字节）"""
        return len(title.encode("utf-8")) <= 64

    @staticmethod
    def validate_digest(digest: str) -> bool:
        """验证摘要长度（UTF-8 编码不超过 120 字节）"""
        return len(digest.encode("utf-8")) <= 120

    @staticmethod
    def truncate_title(title: str) -> str:
        """截断标题至 64 字节以内"""
        encoded = title.encode("utf-8")
        if len(encoded) <= 64:
            return title
        # 逐步截断，确保不截断半个 UTF-8 字符
        truncated = encoded[:64].decode("utf-8", errors="ignore")
        return truncated

    @staticmethod
    def truncate_digest(digest: str) -> str:
        """截断摘要至 120 字节以内"""
        encoded = digest.encode("utf-8")
        if len(encoded) <= 120:
            return digest
        return encoded[:120].decode("utf-8", errors="ignore")
