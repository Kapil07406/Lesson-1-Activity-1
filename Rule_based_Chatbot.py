import re
import random
from datetime import datetime, timezone, timedelta
from colorama import Fore, Style, init


# Initialize colorama (autoreset ensures each print resets after use)
init(autoreset=True)

# -----------------------------
# GLOBAL DATA & SIMPLE "MEMORY"
# -----------------------------
destinations = {
    "beaches": ["Bali", "Maldives", "Phuket"],
    "mountains": ["Swiss Alps", "Rocky Mountains", "Himalayas"],
    "cities": ["Tokyo", "Paris", "New York"]
}

jokes = [
    "Why don't programmers like nature? Too many bugs!",
    "Why did the computer go to the doctor? Because it had a virus!",
    "Why do travelers always feel warm? Because of all their hot spots!"
]

# Simulated weather data (no real API calls)
fake_weather = {
    "bali": "Sunny with light breeze, 30°C.",
    "maldives": "Clear skies, 29°C.",
    "phuket": "Partly cloudy, 31°C.",
    "tokyo": "Cool and dry, 18°C.",
    "paris": "Cloudy with a chance of rain, 15°C.",
    "new york": "Windy and chilly, 10°C."
}

# Simulated news data
fake_news = {
    "travel": [
        "New eco-friendly resorts are trending this year.",
        "More airlines are adding non-stop international routes."
    ],
    "tech": [
        "AI assistants are helping travelers plan smarter trips.",
        "New travel apps make itinerary planning easier than ever."
    ],
    "general": [
        "Tourism is bouncing back worldwide.",
        "Many cities are promoting local cultural festivals for tourists."
    ]
}

# Simple city time offsets (relative to UTC)
city_time_offsets = {
    "tokyo": 9,
    "paris": 1,
    "new york": -5,
    "delhi": 5.5,
    "london": 0
}

# Simple in-memory state
state = {
    "name": None,
    "last_suggested_destination": None
}

HISTORY_FILE = "travelbot_history.txt"

# -----------------------------
# HELPER FUNCTIONS
# -----------------------------

def normalize_input(text: str) -> str:
    """Normalize user input: trim spaces, lower-case, single spaces."""
    return re.sub(r"\s+", " ", text.strip().lower())


def log_history(line: str):
    """Append a line to conversation history file."""
    try:
        with open(HISTORY_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        # In a simple school project we can safely ignore file errors
        pass


def load_history():
    """Load and print last few lines of history if available."""
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
        if lines:
            print(Fore.MAGENTA + Style.BRIGHT + "\nTravelBot: Here's a bit of our previous conversation history:")
            for line in lines[-5:]:  # show last 5 lines
                print(Fore.MAGENTA + line.strip())
            print()
    except FileNotFoundError:
        # No history yet – that's fine
        pass


def print_bot(message: str, color=Fore.CYAN, bright=True):
    """Centralized print function for bot messages with style."""
    style = Style.BRIGHT if bright else Style.NORMAL
    print(color + style + f"TravelBot: {message}")


def print_user_prompt(prompt: str):
    """Print a user prompt in a consistent style."""
    return input(Fore.YELLOW + Style.BRIGHT + prompt)


# -----------------------------
# INTENT DETECTION (KEYWORD + REGEX)
# -----------------------------

# Keyword lists for better matching
KEYWORDS = {
    "recommend": ["recommend", "suggest", "trip", "destination"],
    "packing": ["pack", "packing", "luggage", "bag"],
    "joke": ["joke", "funny", "laugh"],
    "weather": ["weather", "temperature", "climate"],
    "news": ["news", "update", "headline"],
    "time": ["time", "clock", "current time"],
    "help": ["help", "options", "menu"],
    "memory": ["remember", "last place", "previous destination", "history"]
}

def matches_intent(user_input: str, intent: str) -> bool:
    """
    Check if user_input matches a given intent using:
    - Keyword list
    - Regular expressions for word boundaries
    """
    keywords = KEYWORDS.get(intent, [])
    for word in keywords:
        # \b ensures we match full words like "time" but not "sometime"
        pattern = r"\b" + re.escape(word) + r"\b"
        if re.search(pattern, user_input):
            return True
    return False

# NOTE (NLP IDEA):
# In future, instead of only keyword+regex, we could use NLP to:
# - Detect user intent (recommendation, packing, weather, etc.)
# - Extract entities like city names, number of days, dates
# - Understand phrases like "I feel cold, what should I pack?" (intent: packing)


# -----------------------------
# CORE FEATURES
# -----------------------------

def recommend():
    print_bot("What kind of place would you like to visit: beaches, mountains, or cities?")
    preference = normalize_input(print_user_prompt("You: "))

    if preference in destinations:
        suggestion = random.choice(destinations[preference])
        state["last_suggested_destination"] = suggestion  # remember
        print_bot(f"How about {suggestion}?", color=Fore.GREEN)
        print_bot("Do you like it? (yes/no)", color=Fore.CYAN)
        answer = normalize_input(print_user_prompt("You: "))

        if answer == "yes":
            print_bot(f"Awesome! Enjoy {suggestion}!", color=Fore.GREEN)
        elif answer == "no":
            print_bot("No problem, let's try another...", color=Fore.RED)
            recommend()
        else:
            print_bot("I didn't quite get that, I'll suggest again.", color=Fore.RED)
            recommend()
    else:
        print_bot("Sorry, I don't have that type of destination yet.", color=Fore.RED)

    show_help()


def packing_tips():
    print_bot("Where are you traveling to?")
    location = normalize_input(print_user_prompt("You: "))
    print_bot("How many days will you stay?")
    days = normalize_input(print_user_prompt("You: "))

    print_bot(f"Packing tips for {days} days in {location}:", color=Fore.GREEN)
    print(Fore.GREEN + "- Pack versatile clothes.")
    print(Fore.GREEN + "- Bring chargers/adapters.")
    print(Fore.GREEN + "- Check the weather forecast.")
    print(Fore.GREEN + "- Carry basic medicines and toiletries.")


def tell_joke():
    print(Fore.YELLOW + Style.BRIGHT + f"TravelBot: {random.choice(jokes)}")


# -------- NEW FEATURE 1: FAKE WEATHER --------
def weather_info():
    print_bot("For which city or place do you want the weather?")
    city = normalize_input(print_user_prompt("You: "))
    # Try exact city or fallback to generic reply
    info = fake_weather.get(city, None)
    if info:
        print_bot(f"The current (simulated) weather in {city.title()} is: {info}", color=Fore.GREEN)
    else:
        print_bot(f"I don't have real-time data, but let's assume it's pleasant in {city.title()}!", color=Fore.GREEN)


# -------- NEW FEATURE 2: FAKE NEWS --------
def news_updates():
    print_bot("What kind of news do you want? (travel/tech/general)")
    category = normalize_input(print_user_prompt("You: "))
    if category not in fake_news:
        category = "general"
    headline = random.choice(fake_news[category])
    print_bot(f"Here is your latest (simulated) {category} news:", color=Fore.GREEN)
    print(Fore.CYAN + "- " + headline)

    # NLP IDEA:
    # In future, NLP could detect categories from user sentences
    # like "Tell me what's new in technology for travelers" → category: travel + tech


# -------- NEW FEATURE 3: LOCAL TIME --------
def local_time():
    print_bot("For which city do you want to know the local time? (e.g., Tokyo, Paris, New York, Delhi, London)")
    city = normalize_input(print_user_prompt("You: "))
    offset = city_time_offsets.get(city, None)

    if offset is None:
        print_bot("I don't know that city exactly, but I can tell you UTC time instead.", color=Fore.RED)
        now_utc = datetime.now(timezone.utc)
        print_bot(f"Current UTC time is {now_utc.strftime('%Y-%m-%d %H:%M:%S')}", color=Fore.GREEN)
    else:
        # handle half-hour offsets like 5.5
        hours = int(offset)
        minutes = int((offset - hours) * 60)
        tz = timezone(timedelta(hours=hours, minutes=minutes))
        now_city = datetime.now(tz)
        print_bot(f"The local time in {city.title()} is {now_city.strftime('%Y-%m-%d %H:%M:%S')}", color=Fore.GREEN)


# -------- OPTIONAL MEMORY FEATURE --------
def show_memory():
    last_dest = state.get("last_suggested_destination")
    if last_dest:
        print_bot(f"I remember last time I suggested: {last_dest}. Do you still like it?", color=Fore.MAGENTA)
    else:
        print_bot("I don't have any travel memories with you yet. Let's create one!", color=Fore.MAGENTA)


# -----------------------------
# HELP / MENU
# -----------------------------

def show_help():
    print(Fore.MAGENTA + Style.BRIGHT + "\nI can:")
    print(Fore.GREEN + "- Suggest travel spots (say something with 'recommend', 'suggest', or 'trip')")
    print(Fore.GREEN + "- Offer packing tips (mention 'pack' or 'packing')")
    print(Fore.GREEN + "- Tell a joke (say 'joke' or 'funny')")
    print(Fore.GREEN + "- Give (simulated) weather info (say 'weather' or 'temperature')")
    print(Fore.GREEN + "- Share (simulated) news updates (say 'news' or 'update')")
    print(Fore.GREEN + "- Tell local time in cities (say 'time' or 'clock')")
    print(Fore.GREEN + "- Recall our last destination or show history (say 'remember' or 'history')")
    print(Fore.CYAN + "Type 'exit' or 'bye' to end.\n")


# -----------------------------
# MAIN CHAT LOOP
# -----------------------------

def chat():
    print_bot("Hello! I'm TravelBot.")
    name = print_user_prompt("Your name? ")
    state["name"] = name.strip()
    print_bot(f"Nice to meet you, {state['name']}!", color=Fore.GREEN)

    # Load previous history (if any)
    load_history()

    show_help()

    while True:
        user_raw = print_user_prompt(f"{state['name']}: ")
        log_history(f"{state['name']}: {user_raw}")

        user_input = normalize_input(user_raw)

        if matches_intent(user_input, "recommend"):
            recommend()
        elif matches_intent(user_input, "packing"):
            packing_tips()
        elif matches_intent(user_input, "joke"):
            tell_joke()
        elif matches_intent(user_input, "weather"):
            weather_info()
        elif matches_intent(user_input, "news"):
            news_updates()
        elif matches_intent(user_input, "time"):
            local_time()
        elif matches_intent(user_input, "memory"):
            show_memory()
        elif matches_intent(user_input, "help"):
            show_help()
        elif "exit" in user_input or "bye" in user_input:
            print_bot("Safe travels! Goodbye!", color=Fore.CYAN)
            log_history("TravelBot: Safe travels! Goodbye!")
            break
        else:
            # NLP IDEA:
            # In future, we could use NLP to understand more complex messages
            # instead of just saying "rephrase".
            print_bot("I'm not sure I understood. Could you rephrase?", color=Fore.RED)

# Run the chatbot
if __name__ == "__main__":
    chat()
