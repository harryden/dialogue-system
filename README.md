# Frame-Based Dialogue System

A small chatbot for weather, restaurant and transit requests, inspired by
[GUS](https://doi.org/10.1016/0004-3702(77)90018-2), a 1977 dialogue system. Built as two versions, one simpler than the other.

One is a flat keyword matcher. The other rebuilds around frames that contain
other frames, where demons and servants appear.

## First implementation

```bash
python3 chatbot_first_implementation.py
```

Intent comes from a substring match against a keyword list. Each topic is a
`Frame` with two named slots. Slots hold plain values, not frames, so nothing
nests. `update_frame` tries every empty slot on each utterance, so one sentence
can fill both.

Matching is exact. Slot values come from scanning `data/valid_values.json` with
a word boundary regex, and only values in that file are accepted. No fuzzy
matching, no edit distance, no spelling correction: `göteborg` is rejected,
`gothenburg` is accepted. The report lists this as a weakness.

Code from appendix A.1 of the report, with two differences. Reads the data file
from `data/`, and some comments are reworded. Nothing else differs.

## Second implementation

```bash
python3 chatbot_second_implementation.py
```

Everything is a `Frame`. A leaf frame holds a value and knows how to extract and
validate one. A non-leaf frame holds other frames in its slots, so
`WeatherFrame` contains a `LocationFrame` and a `DateFrame`. `fill` walks that
tree recursively.

`prompt` is the demon, marked as such in the source. An incomplete frame asks
for what is missing. A leaf asks for its own value; a non-leaf asks for all
unfilled slots at once. `servants` holds callables that `run` invokes once slots
are filled, which is how `WeatherFrame` offers to fetch a forecast. `TopicFrame`
picks the task frame and corresponds to the dialog frame in GUS.

Transcribed from appendix A.2 of the report. Never committed at the time. Two
changes after transcribing, each in its own commit:

- Submitted code called `.take(5)` on a list, which is not a list method, so any
  unrecognised input at a leaf prompt raised `AttributeError`. Changed to `[:5]`.
- Data file path now points at `data/`, matching the first implementation.

Commit `73997b1` holds the transcription before either change.

## Limitations

Neither version changes topic once a frame is open. Answering "I want to know
the weather in London" while the restaurant frame waits for a location takes
`london` as the restaurant location and carries on. The report gives this as a
weakness of the first version. It holds for the second too.

In the second version an opening utterance fills only one level of the
hierarchy. `weather barcelona tomorrow` sets the topic and nothing else, then
location and date are asked for again. Answering `barcelona tomorrow` at that
prompt fills both, since they sit at the same level. The report says catching
everything in one go proved difficult with the recursive design, and that this
version was deemed good enough.

Both versions run on static data. Nothing is fetched; the final step prints what
the system would do.

`examples/sample_dialogues.md` shows all of this, captured by running the code.

## Data

`data/valid_values.json` holds 70 locations, 61 cuisines, 15 date expressions,
29 time expressions and 3 topic names. Slot values outside that file are
rejected. Intent keywords are not in it; they sit in `KEYWORDS` in both scripts.

## Layout

```
chatbot_first_implementation.py    appendix A.1, flat frames
chatbot_second_implementation.py   appendix A.2, recursive frames
data/valid_values.json             accepted values
examples/sample_dialogues.md       captured transcripts
docs/report.pdf                    course report
```

## Background

DAT410 Design of AI Systems at Chalmers, module 7 Dialogue Systems, spring 2025.
Group project with Elvina Fahlgren, and the report opens with a joint
declaration of equal participation. Scored 100/100.

Requires Python 3.7 or newer.
