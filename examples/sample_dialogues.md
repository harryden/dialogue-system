# Sample Dialogues

Every transcript below was captured by running the code in this repo through a
pseudo-terminal and pasting the output. None of them were written by hand.

The example values in prompts (`e.g., Chicago, Jakarta`) come from
`random.sample`, so they differ on every run. The rest is deterministic.

## First implementation

Run with `python3 chatbot_first_implementation.py`.

### Slots filled one at a time

```
Ola Larsson: Welcome to your digital assistant Ola Larsson. How can I help you?
You: weather
Ola Larsson: What location? (e.g., Chicago, Jakarta)
You: Stockholm
Ola Larsson: What date? (e.g., thursday, this month)
You: tomorrow
Ola Larsson: Fetching weather for stockholm on tomorrow.
Ola Larsson: Is there anything else I can help you with? (yes/no)
You: no
Ola Larsson: Goodbye!
```

### Both slots filled from the opening utterance

```
Ola Larsson: Welcome to your digital assistant Ola Larsson. How can I help you?
You: What's the weather like in Stockholm tomorrow?
Ola Larsson: Fetching weather for stockholm on tomorrow.
Ola Larsson: Is there anything else I can help you with? (yes/no)
You: no
Ola Larsson: Goodbye!
```

### Restaurant

```
Ola Larsson: Welcome to your digital assistant Ola Larsson. How can I help you?
You: I want to find a restaurant
Ola Larsson: What location? (e.g., Brussels, St. Petersburg)
You: Gothenburg
Ola Larsson: What cuisine? (e.g., hungarian, low-carb)
You: Italian
Ola Larsson: Searching for italian restaurants near gothenburg.
Ola Larsson: Is there anything else I can help you with? (yes/no)
You: no
Ola Larsson: Goodbye!
```

### Transit

```
Ola Larsson: Welcome to your digital assistant Ola Larsson. How can I help you?
You: When is the next bus in Oslo?
Ola Larsson: What time? (e.g., 4 pm, 5 am)
You: evening
Ola Larsson: Retrieving transit info for oslo at evening.
Ola Larsson: Is there anything else I can help you with? (yes/no)
You: no
Ola Larsson: Goodbye!
```

### Matching is exact, so near misses are rejected

`göteborg` and `frday` are not in `data/valid_values.json`, so neither is
accepted. This is the behaviour the course report gives as a weakness.

```
Ola Larsson: Welcome to your digital assistant Ola Larsson. How can I help you?
You: weather
Ola Larsson: What location? (e.g., Moscow, Prague)
You: göteborg
Ola Larsson: I didn't recognize that location. Please provide a valid location (e.g., Mumbai, Bangkok).
You: gothenburg
Ola Larsson: What date? (e.g., thursday, this month)
You: frday
Ola Larsson: I didn't recognize that date. Please provide a valid date (e.g., monday, next month).
You: friday
Ola Larsson: Fetching weather for gothenburg on friday.
Ola Larsson: Is there anything else I can help you with? (yes/no)
You: no
Ola Larsson: Goodbye!
```

### The topic cannot be changed once a frame is open

Asking for the weather while the restaurant frame is waiting on a slot does not
switch topic. `london` is taken as the restaurant location and the frame
continues.

```
Ola Larsson: Welcome to your digital assistant Ola Larsson. How can I help you?
You: I want to eat
Ola Larsson: What location? (e.g., Dublin, Las Vegas)
You: I want to know the weather in London
Ola Larsson: What cuisine? (e.g., low-sodium, czech)
You: italian
Ola Larsson: Searching for italian restaurants near london.
Ola Larsson: Is there anything else I can help you with? (yes/no)
You: no
Ola Larsson: Goodbye!
```

## Second implementation

Run with `python3 chatbot_second_implementation.py`.

### Both slots filled at one level

```
Ola Larsson: Welcome! How can I assist you today?
Ola Larsson: Please provide topic (e.g., restaurant, weather) 
You: weather
Ola Larsson: Please provide the following: location, date
You: barcelona tomorrow
Ola Larsson: Fetch weather for Barcelona on Tomorrow? (yes/no) yes
Ola Larsson: Fetching weather for Barcelona on Tomorrow...
Ola Larsson: Would you like to continue? (yes/no) no
Ola Larsson: Goodbye!
```

### One slot at a time

Giving only the location makes the date slot prompt for itself.

```
Ola Larsson: Welcome! How can I assist you today?
Ola Larsson: Please provide topic (e.g., restaurant, transit) 
You: weather
Ola Larsson: Please provide the following: location, date
You: barcelona
Ola Larsson: Please provide date (e.g., today, this month) 
You: tomorrow
Ola Larsson: Fetch weather for Barcelona on Tomorrow? (yes/no) yes
Ola Larsson: Fetching weather for Barcelona on Tomorrow...
Ola Larsson: Would you like to continue? (yes/no) no
Ola Larsson: Goodbye!
```

### An opening utterance only fills one level of the hierarchy

`weather barcelona tomorrow` sets the topic and nothing else. The location and
date are asked for again, and answering `barcelona tomorrow` at the next prompt
fills both, because they sit at the same level. The report describes this
limitation and says solving it in the recursive design proved difficult.

```
Ola Larsson: Welcome! How can I assist you today?
Ola Larsson: Please provide topic (e.g., transit, weather) 
You: weather barcelona tomorrow
Ola Larsson: Please provide the following: location, date
You: barcelona tomorrow
Ola Larsson: Fetch weather for Barcelona on Tomorrow? (yes/no) yes
Ola Larsson: Fetching weather for Barcelona on Tomorrow...
Ola Larsson: Would you like to continue? (yes/no) no
Ola Larsson: Goodbye!
```

### Unrecognised input

```
Ola Larsson: Welcome! How can I assist you today?
Ola Larsson: Please provide topic (e.g., weather, restaurant) 
You: hello there
Ola Larsson: Invalid topic. Valid options: transit, restaurant, weather.
Ola Larsson: Please provide topic (e.g., transit, weather) 
You: weather
Ola Larsson: Please provide the following: location, date
You: barcelona tomorrow
Ola Larsson: Fetch weather for Barcelona on Tomorrow? (yes/no) yes
Ola Larsson: Fetching weather for Barcelona on Tomorrow...
Ola Larsson: Would you like to continue? (yes/no) no
Ola Larsson: Goodbye!
```

As submitted, this path crashed with `AttributeError: 'list' object has no
attribute 'take'`. See the README for what was changed.

### Restaurant, with the servant asking before it acts

```
Ola Larsson: Welcome! How can I assist you today?
Ola Larsson: Please provide topic (e.g., restaurant, weather) 
You: i want to eat
Ola Larsson: Please provide the following: location, cuisine
You: italian barcelona
Ola Larsson: Search Italian restaurants in Barcelona (yes/no) yes
Ola Larsson: Searching Italian restaurants in Barcelona...
Ola Larsson: Would you like to continue? (yes/no) no
Ola Larsson: Goodbye!
```

### The topic cannot be changed here either

```
Ola Larsson: Welcome! How can I assist you today?
Ola Larsson: Please provide topic (e.g., weather, restaurant) 
You: restaurant
Ola Larsson: Please provide the following: location, cuisine
You: actually i want the weather in london
Ola Larsson: Please provide cuisine (e.g., australian, low-sodium) 
You: london italian
Ola Larsson: Search Italian restaurants in London (yes/no) yes
Ola Larsson: Searching Italian restaurants in London...
Ola Larsson: Would you like to continue? (yes/no) no
Ola Larsson: Goodbye!
```
