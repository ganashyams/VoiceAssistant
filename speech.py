import pyttsx3
import gc


class TextToSpeech:

    def __init__(self):

        self.rate = 170
        self.volume = 1.0
        self.voice_id = None

        self._load_voice()

        print("Text-to-Speech system initialized!")

    def _load_voice(self):

        try:
            engine = pyttsx3.init()

            voices = engine.getProperty("voices")

            if voices:
                self.voice_id = voices[0].id

            engine.stop()
            del engine

            gc.collect()

        except Exception as error:
            print("Voice initialization error:", error)

    def speak(self, text):

        if not text:
            return

        text = str(text).strip()

        if not text:
            return

        print("\nAstra:", text)

        engine = None

        try:

            engine = pyttsx3.init()

            engine.setProperty("rate", self.rate)
            engine.setProperty("volume", self.volume)

            if self.voice_id:
                engine.setProperty("voice", self.voice_id)

            engine.say(text)
            engine.runAndWait()

            engine.stop()

        except Exception as error:

            print("Speech output error:", error)

        finally:

            if engine is not None:

                try:
                    engine.stop()
                    del engine

                except Exception:
                    pass

            gc.collect()