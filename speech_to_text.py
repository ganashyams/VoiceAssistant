import sounddevice as sd
import speech_recognition as sr
import numpy as np


class SpeechToText:

    def __init__(self):

        self.sample_rate = 16000
        self.device_id = 1
        self.language = "en-IN"
        self.channels = 1

        self.recognizer = sr.Recognizer()

        print("Speech recognition system initialized!")

    def listen(self):

        print("\nPress ENTER to start recording...")

        try:

            input()

            print("\nRecording started!")
            print("Speak naturally. Press ENTER when finished.")

            audio_chunks = []
            audio_status = []

            def audio_callback(indata, frames, time_info, status):

                if status:
                    audio_status.append(str(status))

                audio_chunks.append(indata.copy())

            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype="int16",
                device=self.device_id,
                callback=audio_callback
            ):

                input()

            print("\nRecording stopped!")
            print("Processing your voice...")

            if not audio_chunks:

                print("No audio recorded.")
                return None

            # Combine recorded audio
            audio_array = np.concatenate(
                audio_chunks,
                axis=0
            )

            # Calculate recording duration
            duration = len(audio_array) / self.sample_rate

            if duration < 0.5:

                print("Recording too short. Please try again.")
                return None

            # Check audio quality
            audio_float = audio_array.astype(np.float32)

            rms = np.sqrt(
                np.mean(audio_float ** 2)
            )

            peak = np.max(np.abs(audio_float))

            print(f"Recording duration: {duration:.2f} seconds")

            if rms < 100:
                print("Warning: Microphone volume seems very low.")

            if peak > 32000:
                print("Warning: Audio may be distorted.")

            if audio_status:
                print("Audio warning:", audio_status)

            # Convert audio to SpeechRecognition format
            audio_bytes = audio_array.tobytes()

            audio = sr.AudioData(
                audio_bytes,
                self.sample_rate,
                2
            )

            # Recognize Indian English
            text = self.recognizer.recognize_google(
                audio,
                language=self.language
            )

            print("\nYou:", text)

            return text

        except sr.UnknownValueError:

            print("Sorry, I couldn't understand your voice.")
            return None

        except sr.RequestError as error:

            print("Speech recognition internet error:", error)
            return None

        except KeyboardInterrupt:

            print("\nRecording cancelled.")
            return None

        except Exception as error:

            print("Recording error:", error)
            return None