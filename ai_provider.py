from abc import ABC, abstractmethod


class AIProvider(ABC):

    """
    Common interface for all Astra AI providers.

    Every AI provider must implement generate().
    """

    @abstractmethod
    def generate(self, messages, system_instruction):
        pass

    @abstractmethod
    def is_available(self):
        pass