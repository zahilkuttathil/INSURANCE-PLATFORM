"""Publication adapters for marketplace manifests."""

from .copilot_studio import publish_to_copilot_studio
from .foundry import publish_to_foundry
from .m365 import publish_to_m365

__all__ = ["publish_to_copilot_studio", "publish_to_foundry", "publish_to_m365"]
