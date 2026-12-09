from abc import ABC, abstractmethod

class GPUAdapter(ABC):
    """Platform-specific GPU telemetry contract.

    Implementations must return None for unavailable metrics rather than
    fabricating values. GPU support is optional and must never block startup.
    """
    @abstractmethod
    def collect(self) -> list[dict]:
        raise NotImplementedError
