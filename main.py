import re

from speech import TextToSpeech
from speech_to_text import SpeechToText
from ai_brain import AIBrain
from actions import ComputerActions
from memory import Memory


EXIT_PHRASES = {
    "exit",
    "quit",
    "stop",
    "goodbye",
    "shut down"
}


PROFILE_ALIASES = {
    "programming level": "coding level",
    "coding experience": "coding level",
    "programming experience": "coding level",
    "name": "name",
    "location": "location",
    "city": "location",
    "coding level": "coding level"
}


PREFERENCE_ALIASES = {
    "explanation style": "explanation",
    "explanation preference": "explanation",
    "answer style": "response style",
    "response preference": "response style",
    "response style": "response style",
    "explanation": "explanation"
}


PROFILE_FIELDS = {
    "name",
    "coding level",
    "location"
}


PREFERENCE_FIELDS = {
    "explanation",
    "response style"
}


# -----------------------------------------
# CLEAN TEXT
# -----------------------------------------

def clean_text(text):

    return text.lower().strip(" .!?,")


# -----------------------------------------
# CLEAN VALUES
# -----------------------------------------

def clean_value(value):

    return value.strip().rstrip(" .!?,")


# -----------------------------------------
# NORMALIZE FIELD NAMES
# -----------------------------------------

def normalize_profile_key(key):

    key = key.strip().lower()

    return PROFILE_ALIASES.get(key, key)


def normalize_preference_key(key):

    key = key.strip().lower()

    return PREFERENCE_ALIASES.get(key, key)


# -----------------------------------------
# FORMAT INFORMATION
# -----------------------------------------

def show_dictionary(title, information):

    if not information:

        return f"I don't have any {title} saved yet."

    result = []

    for key, value in information.items():

        display_key = key.replace("_", " ")

        result.append(f"{display_key}: {value}")

    return title.capitalize() + ": " + "; ".join(result)


# -----------------------------------------
# SAVE PROFILE
# -----------------------------------------

def save_profile(memory, key, value):

    key = normalize_profile_key(key)
    value = clean_value(value)

    if not key or not value:

        return "I couldn't save that information."

    if memory.set_profile(key, value):

        return f"I've updated your {key} in your personal profile."

    return "I couldn't update your profile."


# -----------------------------------------
# SAVE PREFERENCE
# -----------------------------------------

def save_preference(memory, key, value):

    key = normalize_preference_key(key)
    value = clean_value(value)

    if key == "response style":

        value = re.sub(
            r"\bconscious answers\b",
            "concise answers",
            value,
            flags=re.IGNORECASE
        )

    if not key or not value:

        return "I couldn't save that preference."

    if memory.set_preference(key, value):

        return f"I've updated your {key} preference."

    return "I couldn't update that preference."


# -----------------------------------------
# CORRECT PROFILE FIELD
# -----------------------------------------

def correct_profile_field(memory, old_key, new_key):

    old_key = normalize_profile_key(old_key)
    new_key = normalize_profile_key(new_key)

    profile = memory.get_profile()

    old_value = profile.get(old_key)

    if old_value is None:

        return False

    if old_key == new_key:

        return False

    # Save the new field first.
    if not memory.set_profile(new_key, old_value):

        return False

    # Delete the old field only after successful saving.
    memory.delete_profile_item(old_key)

    return True


# -----------------------------------------
# RETRIEVE PROFILE INFORMATION
# -----------------------------------------

def get_profile_information(memory, key):

    key = normalize_profile_key(key)

    profile = memory.get_profile()

    value = profile.get(key)

    if value is None:

        return f"I don't have your {key} saved in my profile."

    return f"Your {key} is {value}."


# -----------------------------------------
# RETRIEVE PREFERENCES
# -----------------------------------------

def get_preference_information(memory, key):

    key = normalize_preference_key(key)

    preferences = memory.get_preferences()

    value = preferences.get(key)

    if value is None:

        return f"I don't have your {key} preference saved."

    return f"Your {key} preference is {value}."


# -----------------------------------------
# DELETE PROFILE INFORMATION
# -----------------------------------------

def delete_profile(memory, key):

    key = normalize_profile_key(key)

    if memory.delete_profile_item(key):

        return f"I've removed {key} from your personal profile."

    return f"I couldn't find {key} in your personal profile."


# -----------------------------------------
# DELETE PREFERENCE
# -----------------------------------------

def delete_preference(memory, key):

    key = normalize_preference_key(key)

    if memory.delete_preference(key):

        return f"I've removed your {key} preference."

    return f"I couldn't find your {key} preference."

# -----------------------------------------
# REQUEST UPDATE CONFIRMATION
# -----------------------------------------

def request_update_confirmation(pending_update, update_type, key, value):

    pending_update["type"] = update_type
    pending_update["key"] = key
    pending_update["value"] = value

    return (
        f"I heard your {key} as {value}. "
        f"Should I save that?"
    )

# -----------------------------------------
# HANDLE UPDATE CONFIRMATION
# -----------------------------------------

def handle_update_confirmation(normalized, memory, pending_update):

    if not pending_update:

        return None

    # CONFIRM UPDATE

    if normalized in (
    "yes",
    "yeah",
    "yep",
    "correct",
    "save it",
    "confirm",
    "yes save it",
    "yes please",
    "yeah save it",
    "go ahead",
    "sure"
):

        update_type = pending_update["type"]
        key = pending_update["key"]
        value = pending_update["value"]

        pending_update.clear()

        if update_type == "profile":

            return save_profile(memory, key, value)

        elif update_type == "preference":

            return save_preference(memory, key, value)

    # REJECT UPDATE

    if normalized in ("no", "nope", "don't save", "do not save", "cancel"):

        pending_update.clear()

        return "Okay, I won't save that information."

    # UNCLEAR RESPONSE

    return "Please say yes to save the information or no to cancel."


# -----------------------------------------
# PERSONALISATION COMMAND HANDLER
# -----------------------------------------

def handle_personalisation(command, normalized, memory, pending_update):

    # SHOW PROFILE

    if normalized in (
        "show my profile",
        "what is my profile",
        "tell me about my profile",
        "read my profile",
        "read out my profile",
        "what do you know about me"
    ):

        return show_dictionary(
            "personal profile",
            memory.get_profile()
        )

    # SHOW PREFERENCES

    if normalized in (
        "show my preferences",
        "show my preference",
        "what are my preferences",
        "what is my preference",
        "read my preferences"
    ):

        return show_dictionary(
            "saved preferences",
            memory.get_preferences()
        )

    # RETRIEVE INDIVIDUAL PROFILE INFORMATION

    profile_questions = {
        "what is my name": "name",
        "what's my name": "name",
        "tell me my name": "name",

        "what is my coding level": "coding level",
        "what's my coding level": "coding level",
        "what is my programming level": "coding level",
        "what is my coding experience": "coding level",

        "what is my location": "location",
        "where do i live": "location",
        "where am i from": "location"
    }

    if normalized in profile_questions:

        return get_profile_information(
            memory,
            profile_questions[normalized]
        )

    # RETRIEVE INDIVIDUAL PREFERENCE

    preference_questions = {
        "what is my explanation preference": "explanation",
        "what is my explanation style": "explanation",
        "what is my response style": "response style",
        "what is my answer style": "response style"
    }

    if normalized in preference_questions:

        return get_preference_information(
            memory,
            preference_questions[normalized]
        )

    # CORRECT PROFILE FIELD NAME

    correction = re.search(
        r"(?:not|isn't)\s+(.+?)\s+(?:it's|it is)\s+(.+)",
        command,
        flags=re.IGNORECASE
    )

    if correction:

        old_key = correction.group(1).strip()
        new_key = clean_value(correction.group(2))

        if correct_profile_field(
            memory,
            old_key,
            new_key
        ):

            return (
                f"I've corrected your profile field "
                f"from {old_key} to {new_key}."
            )

    # CORRECT NAME USING SPOKEN LETTERS

    if "spelling of my name" in normalized:

        before_phrase = normalized.split(
            "spelling of my name",
            1
        )[0]

        letters = re.findall(
            r"\b[a-z]\b",
            before_phrase
        )

        if len(letters) >= 5:

            name = "".join(letters)

            return save_profile(
                memory,
                "name",
                name.capitalize()
            )

    # UPDATE NAME

    name_match = re.search(
        r"(?:remember\s+)?my name is (.+)",
        command,
        flags=re.IGNORECASE
    )

    if name_match:

        name = clean_value(name_match.group(1))

        return request_update_confirmation(
            pending_update,
            "profile",
            "name",
            name
        )

    # UPDATE PREFERENCE

    preference_match = re.search(
        r"(?:remember\s+)?my preference for (.+?) is (.+)",
        command,
        flags=re.IGNORECASE
    )

    if preference_match:

        key = preference_match.group(1).strip()
        value = preference_match.group(2).strip()

        return request_update_confirmation(
            pending_update,
            "preference",
            key,
            value
        )

    # ALTERNATIVE PREFERENCE WORDING

    preference_match = re.search(
        r"(?:remember\s+)?my (.+?) preference is (.+)",
        command,
        flags=re.IGNORECASE
    )

    if preference_match:

        key = preference_match.group(1).strip()
        value = preference_match.group(2).strip()

        return request_update_confirmation(
            pending_update,
            "preference",
            key,
            value
        )

    # GENERAL RESPONSE STYLE

    preference_match = re.search(
        r"(?:remember\s+)?my preference is (.+)",
        command,
        flags=re.IGNORECASE
    )

    if preference_match:

        value = preference_match.group(1).strip()

        return request_update_confirmation(
            pending_update,
            "preference",
            "response style",
            value
        )

    # SAVE LOCATION

    location_match = re.search(
        r"(?:i am from|i'm from|i live in|my location is) (.+)",
        command,
        flags=re.IGNORECASE
    )

    if location_match:

        location = clean_value(location_match.group(1))

        return request_update_confirmation(
            pending_update,
            "profile",
            "location",
            location
        )

    # SAVE GENERAL PROFILE INFORMATION

    profile_match = re.search(
      r"(?:remember\s+)?(?:my\s+)?(.+?) is (.+)",
        command,
        flags=re.IGNORECASE
    )

    if profile_match:

        key = profile_match.group(1).strip()
        value = profile_match.group(2).strip()

        if not key.startswith("preference"):

            return request_update_confirmation(
                pending_update,
                "profile",
                key,
                value
            )
    # DELETE EXPLICIT PROFILE FIELD

    delete_profile_match = re.search(
        r"(?:forget|forgot|delete|remove) my profile (.+)",
        normalized
    )

    if delete_profile_match:

        return delete_profile(
            memory,
            delete_profile_match.group(1)
        )

    # DELETE EXPLICIT PREFERENCE

    delete_preference_match = re.search(
        r"(?:forget|forgot|delete|remove) my preference for (.+)",
        normalized
    )

    if delete_preference_match:

        return delete_preference(
            memory,
            delete_preference_match.group(1)
        )

    # DELETE NATURAL-LANGUAGE FIELD

    delete_match = re.search(
        r"(?:forget|forgot|delete|remove) my (.+)",
        normalized
    )

    if delete_match:

        key = delete_match.group(1).strip()

        # Remove the word preference from the field name.
        if key.endswith(" preference"):

            key = key[:-len(" preference")].strip()

        profile_key = normalize_profile_key(key)
        preference_key = normalize_preference_key(key)

        if profile_key in PROFILE_FIELDS:

            return delete_profile(
                memory,
                profile_key
            )

        if preference_key in PREFERENCE_FIELDS:

            return delete_preference(
                memory,
                preference_key
            )

        return (
            "I'm not sure whether you want to delete "
            "a profile detail or a preference."
        )

    return None


# -----------------------------------------
# MAIN APPLICATION
# -----------------------------------------

def main():

    print("\nStarting Astra...\n")

    speaker = TextToSpeech()

    listener = SpeechToText()

    memory = Memory()

    

    brain = AIBrain(memory=memory)

    actions = ComputerActions()

    pending_update = {}

    print("\nAstra is ready!")

    speaker.speak(
        "Hello! I am Astra, your personal AI assistant. "
        "How can I help you?"
    )

    while True:

        try:

            user_text = listener.listen()

            if not user_text:

                continue

            command = user_text.strip()

            normalized = clean_text(command)

            reply = None

            # EXIT

            if normalized in EXIT_PHRASES:

                speaker.speak("Goodbye. See you soon!")

                break

            # UPDATE CONFIRMATION

            reply = handle_update_confirmation(
                normalized,
                memory,
                pending_update
            )

            if reply:

                speaker.speak(reply)

                continue

            # PERSONALISATION

            reply = handle_personalisation(
                command,
                normalized,
                memory,
                pending_update
            )

            # TIME

            if reply is None and (
                "time" in normalized
                and any(
                    word in normalized
                    for word in ["what", "tell", "current", "now"]
                )
            ):

                reply = actions.get_time()

            # WEATHER

            elif reply is None and "weather" in normalized:

                location = None

                location_match = re.search(
                    r"\bin\s+(.+)",
                    command,
                    flags=re.IGNORECASE
                )

                if location_match:

                    location = clean_value(
                        location_match.group(1)
                    )

                reply = actions.get_weather(location)

            # GENERAL MEMORY

            elif reply is None and normalized.startswith("remember "):

                fact = command[len("remember "):].strip()

                if fact.lower().startswith("that "):

                    fact = fact[5:].strip()

                if memory.save_memory(fact):

                    reply = "Okay, I'll remember that."

                else:

                    reply = "That memory is already saved or empty."

            # RECALL GENERAL MEMORY

            elif reply is None and normalized in (
                "what do you remember",
                "what do you remember about me",
                "tell me what you remember"
            ):

                saved = memory.get_memories()

                if saved:

                    reply = (
                        "Here is what I remember: "
                        + "; ".join(saved)
                    )

                else:

                    reply = "I don't have any saved memories yet."

            # OPEN APPLICATIONS

            elif reply is None and normalized.startswith("open "):

                app_name = command[5:].strip().rstrip(" .!?")

                reply = actions.open_app(app_name)

            # GOOGLE SEARCH

            elif reply is None and normalized.startswith("search "):

                query = re.sub(
                    r"^search\s+(?:(?:the web|the internet|google)\s+)?(?:for\s+)?",
                    "",
                    command,
                    flags=re.IGNORECASE
                ).strip()

                if query:

                    reply = actions.search_web(query)

                else:

                    reply = "What would you like me to search for?"

            # GEMINI

            if reply is None:

                reply = brain.get_response(command)

            # SAVE CONVERSATION

            if reply:

                memory.add_conversation("user", command)

                memory.add_conversation("model", reply)

                speaker.speak(reply)

        except KeyboardInterrupt:

            print("\nAstra stopped.")

            break

        except Exception as error:

            print("\nAstra error:", error)

            speaker.speak(
                "Something went wrong. Please check the terminal."
            )


if __name__ == "__main__":

    main()