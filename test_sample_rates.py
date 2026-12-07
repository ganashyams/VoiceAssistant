import sounddevice as sd
import speech_recognition as sr
import numpy as np


DEVICE_ID = 1
CHANNELS = 1
LANGUAGE = "en-IN"

recognizer = sr.Recognizer()


def record_audio(sample_rate):

    print(f"\nRecording at {sample_rate} Hz")
    print("Press ENTER to start recording...")

    input()

    audio_chunks = []

    def audio_callback(indata, frames, time_info, status):

        audio_chunks.append(indata.copy())

    try:

        with sd.InputStream(
            samplerate=sample_rate,
            device=DEVICE_ID,
            channels=CHANNELS,
            dtype="int16",
            callback=audio_callback
        ):

            print("Recording started!")
            print("Speak naturally. Press ENTER to stop.")

            input()

        print("Recording stopped!")

        if not audio_chunks:
            print("No audio recorded.")
            return None

        audio_array = np.concatenate(
            audio_chunks,
            axis=0
        )

        duration = len(audio_array) / sample_rate

        print(f"Duration: {duration:.2f} seconds")

        audio = sr.AudioData(
            audio_array.tobytes(),
            sample_rate,
            2
        )

        return audio

    except Exception as error:

        print("Recording error:", error)
        return None


def recognize_audio(audio):

    if audio is None:
        return "No recording available."

    try:

        text = recognizer.recognize_google(
            audio,
            language=LANGUAGE
        )

        return text

    except sr.UnknownValueError:

        return "Speech could not be understood."

    except sr.RequestError as error:

        return f"Google recognition error: {error}"


def main():

    print("\nASTRA - SAMPLE RATE COMPARISON")

    print("\nTEST 1: 44,100 Hz")

    audio_44100 = record_audio(44100)

    print("\nTEST 2: 16,000 Hz")

    audio_16000 = record_audio(16000)

    print("\nProcessing recordings...")

    result_44100 = recognize_audio(audio_44100)

    result_16000 = recognize_audio(audio_16000)

    print("\n========== RESULTS ==========")

    print("\n44,100 Hz:")
    print(result_44100)

    print("\n16,000 Hz:")
    print(result_16000)

    print("\n=============================")


if __name__ == "__main__":

    main()