import pyttsx3


class TextToSpeech:

    def __init__(self):
        # Initialize the speech engine
        self.engine = pyttsx3.init()

        # Configure speech settings
        self.engine.setProperty("rate", 170)
        self.engine.setProperty("volume", 1.0)

        # Get available voices
        self.voices = self.engine.getProperty("voices")

        # Select David (0) or Zira (1)
        self.engine.setProperty("voice", self.voices[0].id)

        print("Text-to-Speech engine initialized successfully!")

    def speak(self, text):
        """Convert text into spoken audio."""

        if not text:
            print("No text provided.")
            return

        print("Assistant:", text)

        self.engine.say(text)
        self.engine.runAndWait()


# Create Text-to-Speech object
tts = TextToSpeech()


# Test multiple sentences
if __name__ == "__main__":

    print("\nTesting Text-to-Speech...\n")

    tts.speak("Hello! I am your personal voice assistant.")

    tts.speak("I can listen to your voice and respond to you.")

    tts.speak("My speech system is working successfully.")

    tts.speak("How can I help you today?")

    print("\nText-to-Speech test completed!")