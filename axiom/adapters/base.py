from abc import ABC, abstractmethod

class BaseModelAdapter(ABC):
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        pass

    @abstractmethod
    async def generate_async(self, prompt: str, **kwargs) -> str:
        pass
