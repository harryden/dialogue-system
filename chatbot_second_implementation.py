import json
import re
import random
from abc import ABC, abstractmethod

# load valid values from the JSON file
with open("data/valid_values.json", "r") as f:
    valid_data = json.load(f)

# define the chat bot name
chat_bot_name = "Ola Larsson"

# define some keywords for each topic
KEYWORDS = {
    "weather": ["weather", "forecast", "temperature"],
    "restaurant": ["restaurant", "food", "eat", "dinner", "lunch", "cuisine"],
    "transit": ["bus", "tram", "transit", "train", "metro"]
}

# function to extract topic from text
def extract_topic(text, valid_values):
    text = text.lower()
    matches = []
    for topic, words in KEYWORDS.items():
        for word in words:
            m = re.search(r'\b' + re.escape(word.lower()) + r'\b', text)
            if m:
                matches.append((m.start(), topic))
    if matches:
        matches.sort(key=lambda x: x[0])
        return matches[0][1]
    return ""

# function to extract a value from text
# uses the valid values to match the text
def extract_value(text, valid_values):
    text = text.lower()
    for item in valid_values:
        if re.search(r'\b' + re.escape(item.lower()) + r'\b', text):
            return item.lower()
    return ""

# function to validate a value against a list of valid values
def validate_value(value, valid_values):
    return value.lower() in [v.lower() for v in valid_values]


# define the frame structure for the chatbot
# idea is to have a tree-like structure of frames, where each frame can have slots
# and each slot is a frame itself
# either a leaf-frame with a value or a non-leaf-frame with slots
class Frame(ABC):
    def __init__(self, name, valid_values=None, extract=None, validate=None):
        self.name = name
        self.value = None
        self.valid_values = valid_values
        self.extract = extract
        self.validate = validate
        self.slots = {}
        self.servants = []

    # check if the frame is a leaf
    def is_leaf(self):
        return not self.slots

    # check if the frame is complete
    # a frame is complete if it is a leaf and has a value
    def is_complete(self):
        if self.is_leaf():
            return self.value is not None
        else:
            return all(slot.is_complete() for slot in self.slots.values())

    # recursive function to fill frame and its slots with value extracted from the text
    # if the frame is a leaf, it tries to extract a value from the text and validate it against the valid values
    # if the frame is not a leaf, it tries to fill its slots
    def fill(self, text):
        if self.is_leaf():
            if self.value is None:
                candidate = self.extract(text, self.valid_values)
                if candidate and self.validate(candidate, self.valid_values):
                    self.value = candidate
                    # if the frame is a leaf and we have a value, we are done here
                    return True
            return False
        else:
            for slot in self.slots.values():
                slot.fill(text)
            # if all slots are complete, we can try to run the frame
            return self.is_complete()

    # this is our 'demon' for a frame
    # if the frame is not complete, it will prompt the user to provide the missing values
    # if the frame is a leaf, it will prompt the user to provide the value
    # else it will prompt the user to provide values for the missing slots
    # meaning it tries to fill several slots at once, on the same level
    def prompt(self):
        if self.is_leaf():
            while self.value is None:
                examples = ', '.join(random.sample(self.valid_values, min(2, len(self.valid_values))))
                user_input = input(f"{chat_bot_name}: Please provide {self.name} (e.g., {examples}) \nYou: ")
                if not self.fill(user_input):
                    print(f"{chat_bot_name}: Invalid {self.name}. Valid options: {', '.join(self.valid_values[:5])}.")
        else:
            missing = [name for name, slot in self.slots.items() if not slot.is_complete()]
            if missing:
                prompt_msg = f"{chat_bot_name}: Please provide the following: " + ", ".join(missing) +"\nYou: "
                user_input = input(prompt_msg)
                for name in missing:
                    self.slots[name].fill(user_input)
                for slot in self.slots.values():
                    if not slot.is_complete():
                        slot.run(user_input)

    # method for running the frame
    # it will try to fill the frame with the initial text
    # if the frame is not complete, it will prompt the user
    # if the frame is complete, it will run the attached servants
    def run(self, initial_text):
        self.fill(initial_text)
        if not self.is_complete():
            self.prompt()
        for servant in self.servants:
            servant(self)

# frame for location
# it has a list of valid locations
class LocationFrame(Frame):
    def __init__(self):
        valid = [loc.lower() for loc in valid_data["locations"]]
        super().__init__("location", valid_values=valid, extract=extract_value, validate=validate_value)

# frame for date
# it has a list of valid dates
class DateFrame(Frame):
    def __init__(self):
        valid = [date.lower() for date in valid_data["dates"]]
        super().__init__("date", valid_values=valid, extract=extract_value, validate=validate_value)

# frame for time
# it has a list of valid times
class TimeFrame(Frame):
    def __init__(self):
        valid = [time.lower() for time in valid_data["times"]]
        super().__init__("time", valid_values=valid, extract=extract_value, validate=validate_value)

# frame for cuisine
# it has a list of valid cuisines
class CuisineFrame(Frame):
    def __init__(self):
        valid = [cuisine.lower() for cuisine in valid_data["cuisines"]]
        super().__init__("cuisine", valid_values=valid, extract=extract_value, validate=validate_value)

# frame for weather
# it has a location and date slot
# it has a servant that will fetch the weather, if the user asks for it
class WeatherFrame(Frame):
    def __init__(self):
        super().__init__("weather")
        self.slots["location"] = LocationFrame()
        self.slots["date"] = DateFrame()
        self.servants.append(self.weather_servant)

    def weather_servant(self, frame):
        loc = frame.slots["location"].value.capitalize()
        date = frame.slots["date"].value.capitalize()
        answer = input(f"{chat_bot_name}: Fetch weather for {loc} on {date}? (yes/no) ")
        if answer.lower() == "yes":
            print(f"{chat_bot_name}: Fetching weather for {loc} on {date}...")

# frame for transit
# it has a location and time slot
# it has a servant that will find transit options, if the user asks for it
class TransitFrame(Frame):
    def __init__(self):
        super().__init__("transit")
        self.slots["location"] = LocationFrame()
        self.slots["time"] = TimeFrame()
        self.servants.append(self.transit_servant)

    def transit_servant(self, frame):
        loc = frame.slots["location"].value.capitalize()
        time_val = frame.slots["time"].value.capitalize()
        answer = input(f"{chat_bot_name}: Find transit options for {loc} at {time_val}? (yes/no) ")
        if answer.lower() == "yes":
            print(f"{chat_bot_name}: Finding transit options for {loc} at {time_val}...")

# frame for restaurant
# it has a location and cuisine slot
# it has a servant that will find restaurants, if the user asks for it
class RestaurantFrame(Frame):
    def __init__(self):
        super().__init__("restaurant")
        self.slots["location"] = LocationFrame()
        self.slots["cuisine"] = CuisineFrame()
        self.servants.append(self.restaurant_servant)

    def restaurant_servant(self, frame):
        loc = frame.slots["location"].value.capitalize()
        cuisine = frame.slots["cuisine"].value.capitalize()
        answer = input(f"{chat_bot_name}: Search {cuisine} restaurants in {loc} (yes/no) ")
        if answer.lower() == "yes":
            print(f"{chat_bot_name}: Searching {cuisine} restaurants in {loc}...")

# defines a frame for picking a topic to discuss
# this is like the dialog frame in GUS
class TopicFrame(Frame):
    def __init__(self):
        valid = [topic.lower() for topic in valid_data["topics"]]
        super().__init__("topic", valid_values=valid, extract=extract_topic, validate=validate_value)
        self.topic_to_frame = {
            "weather": WeatherFrame,
            "transit": TransitFrame,
            "restaurant": RestaurantFrame
        }

    # get the frame for the selected topic
    def get_frame(self):
        return self.topic_to_frame[self.value]() if self.value in self.topic_to_frame else None

# main for running the chatbot
# it will run the topic frame which prompts the user to select a topic
# then it will run the selected frame, recursively prompting the user for missing values if needed
def main():
    print(f"{chat_bot_name}: Welcome! How can I assist you today?")
    while True:
        topic_frame = TopicFrame()
        topic_frame.run("")
        frame = topic_frame.get_frame()
        frame.run("")
        cont = input(f"{chat_bot_name}: Would you like to continue? (yes/no) ").strip().lower()
        if cont == "no":
            print(f"{chat_bot_name}: Goodbye!")
            break
        else:
            if cont == "yes":
                print(f"{chat_bot_name}: How can I assist you next?")

if __name__ == "__main__":
    main()
