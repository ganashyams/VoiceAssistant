import os

from gemini_provider import GeminiProvider


class ModelManager:

    def __init__(self):

        self.providers = {}

        self.active_provider = None

        self.initialize_providers()

    def initialize_providers(self):

        print("\nInitializing Astra AI providers...")

        # Gemini provider

        try:

            gemini = GeminiProvider()

            self.providers["gemini"] = gemini

            if gemini.is_available():

                print("Gemini is available.")

            else:

                print("Gemini is currently unavailable.")

        except Exception as error:

            print("Gemini provider error:", error)

    def select_provider(self, provider_name):

        provider_name = provider_name.lower().strip()

        provider = self.providers.get(provider_name)

        if provider is None:

            return False

        if not provider.is_available():

            return False

        self.active_provider = provider

        print(
            f"Active AI provider: {provider_name}"
        )

        return True

    def get_provider(self):

        if self.active_provider is not None:

            return self.active_provider

        # Default provider selection

        for name, provider in self.providers.items():

            if provider.is_available():

                self.active_provider = provider

                print(
                    f"Selected AI provider: {name}"
                )

                return provider

        return None

    def get_available_providers(self):

        return [

            name

            for name, provider in self.providers.items()

            if provider.is_available()

        ]