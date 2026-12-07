import subprocess
import webbrowser
import urllib.request
import json

from urllib.parse import quote_plus
from datetime import datetime


class ComputerActions:

    def __init__(self):

        self.applications = {

            "notepad": ["notepad.exe"],

            "calculator": ["calc.exe"],

            "file explorer": ["explorer.exe"],

            "explorer": ["explorer.exe"],

            "vscode": ["code"],

            "vs code": ["code"],

            "chrome": [
                "cmd",
                "/c",
                "start",
                "",
                "chrome"
            ]

        }

        self.default_location = "Kunnamkulam"

    # OPEN APPLICATION

    def open_app(self, application):

        application = application.lower().strip()

        if application in (
            "browser",
            "google",
            "google chrome",
            "website"
        ):

            return self.open_browser()

        if application not in self.applications:

            return f"I don't currently know how to open {application}."

        try:

            subprocess.Popen(
                self.applications[application]
            )

            return f"Opening {application}."

        except Exception as error:

            print("Application error:", error)

            return f"I couldn't open {application}."

    def open_application(self, application):

        return self.open_app(application)

    # OPEN BROWSER

    def open_browser(self):

        try:

            opened = webbrowser.open_new_tab(
                "https://www.google.com"
            )

            if opened:

                return "Opening Google in your browser."

            return "I couldn't open your browser."

        except Exception as error:

            print("Browser error:", error)

            return "I couldn't open Google."

    # GOOGLE SEARCH

    def search_web(self, query):

        if not query.strip():

            return "What would you like me to search for?"

        try:

            search_url = (
                "https://www.google.com/search?q="
                + quote_plus(query)
            )

            opened = webbrowser.open_new_tab(search_url)

            if opened:

                return f"Searching Google for {query}."

            return "I couldn't open Google."

        except Exception as error:

            print("Search error:", error)

            return "I couldn't perform the Google search."

    # CURRENT TIME

    def get_time(self):

        current_time = datetime.now().astimezone()

        return (
            "The current time is "
            + current_time.strftime("%I:%M %p")
        )

    # WEATHER DESCRIPTION

    def weather_description(self, code):

        descriptions = {

            0: "Clear sky",
            1: "Mainly clear",
            2: "Partly cloudy",
            3: "Overcast",
            45: "Foggy",
            48: "Depositing rime fog",
            51: "Light drizzle",
            53: "Moderate drizzle",
            55: "Dense drizzle",
            61: "Slight rain",
            63: "Moderate rain",
            65: "Heavy rain",
            71: "Slight snowfall",
            73: "Moderate snowfall",
            75: "Heavy snowfall",
            80: "Rain showers",
            81: "Moderate rain showers",
            82: "Violent rain showers",
            95: "Thunderstorm",
            96: "Thunderstorm with hail",
            99: "Heavy thunderstorm with hail"

        }

        return descriptions.get(
            code,
            "Unknown conditions"
        )

    # LIVE WEATHER

    def get_weather(self, location=None):

        if not location:

            location = self.default_location

        try:

            geocoding_url = (

                "https://geocoding-api.open-meteo.com/v1/search"

                f"?name={quote_plus(location)}"

                "&count=1&language=en&format=json"

            )

            request = urllib.request.Request(

                geocoding_url,

                headers={
                    "User-Agent": "AstraAssistant/1.0"
                }

            )

            with urllib.request.urlopen(

                request,

                timeout=15

            ) as response:

                location_data = json.loads(

                    response.read().decode("utf-8")

                )

            results = location_data.get(
                "results",
                []
            )

            if not results:

                return f"I couldn't find the location {location}."

            place = results[0]

            latitude = place["latitude"]

            longitude = place["longitude"]

            place_name = place["name"]

            weather_url = (

                "https://api.open-meteo.com/v1/forecast"

                f"?latitude={latitude}"

                f"&longitude={longitude}"

                "&current=temperature_2m,"

                "relative_humidity_2m,"

                "apparent_temperature,"

                "precipitation,"

                "weather_code,"

                "wind_speed_10m"

                "&timezone=Asia%2FKolkata"

            )

            request = urllib.request.Request(

                weather_url,

                headers={
                    "User-Agent": "AstraAssistant/1.0"
                }

            )

            with urllib.request.urlopen(

                request,

                timeout=15

            ) as response:

                weather_data = json.loads(

                    response.read().decode("utf-8")

                )

            current = weather_data["current"]

            temperature = current["temperature_2m"]

            feels_like = current["apparent_temperature"]

            humidity = current["relative_humidity_2m"]

            wind = current["wind_speed_10m"]

            code = current["weather_code"]

            description = self.weather_description(code)

            return (

                f"The current weather in {place_name} is {description}. "

                f"The temperature is {temperature} degrees Celsius. "

                f"It feels like {feels_like} degrees Celsius. "

                f"Humidity is {humidity} percent. "

                f"Wind speed is {wind} kilometres per hour."

            )

        except Exception as error:

            print("Weather connection error:", repr(error))

            return (

                "I couldn't connect to the weather service. "

                "Please check your internet connection."

            )