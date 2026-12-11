# Desktop Pet

Desktop Pet is a Python desktop companion built with PySide6. It places an animated cat in a transparent window above other applications. The cat moves around your screen, switches between everyday activities, and opens a local AI chat when you double-click it.

The project combines sprite animation, automatic behavior, mouse interaction, and a conversational companion powered by Ollama.

## Features

- **Animated companion:** 13 animation states, detailed in the table below.
- **Automatic behavior:** activities are selected randomly using configurable weights and durations.
- **Desktop movement:** the cat walks or runs horizontally and turns around at the available screen boundaries.
- **Drag to move:** reposition the cat with the left mouse button.
- **Always visible:** a frameless, transparent window stays above other applications.
- **Local AI chat:** a separate chat window uses `qwen3:4b-instruct` through Ollama.
- **Conversation memory:** messages are saved locally and loaded into future chat sessions.
- **Background replies:** model requests run in a worker thread so the interface can continue responding.
- **System tray controls:** quit the application through its tray icon.

### Animation states

Random selection uses weights totaling **100**. Percentages below describe the chance at a random selection, not the percentage of time spent in a state. Transition-only states have a random selection chance of 0%. Previews are sample frames rendered with the application's animation player.

| State | Probability of appearance | Special instructions / transitions | Duration | Sample frame |
| --- | --- | --- | --- | --- |
| Idle (`IDLE`) | 5% (weight 5) | Initial state at startup; also entered after stretching or waking up. | 2 seconds | ![Idle cat](assets/docs/states/idle.png) |
| Walk (`WALK`) | 35% (weight 35) | Moves horizontally and turns at screen boundaries. No required preceding state. | 8 seconds | ![Walking cat](assets/docs/states/walk.png) |
| Run (`RUN`) | 10% (weight 10) | Moves horizontally at twice the walking speed and turns at screen boundaries. | 4 seconds | ![Running cat](assets/docs/states/run.png) |
| Sit (`SIT`) | 10% (weight 10) | No required preceding state or special follow-up transition. | 4 seconds | ![Sitting cat](assets/docs/states/sit.png) |
| Lie down (`LAY`) | 15% (weight 15) | Plays once, then selects `SLEEP1` or `SLEEP2` with equal probability. Does not require sitting first. | Until animation ends (about 0.96 seconds) | ![Cat lying down](assets/docs/states/lay.png) |
| Sleep, pose 1 (`SLEEP1`) | 0% randomly; 50% after `LAY` | Entered only after lying down; proceeds to `WAKE_UP` when its timer ends. | 15 seconds | ![Sleeping cat pose 1](assets/docs/states/sleep1.png) |
| Sleep, pose 2 (`SLEEP2`) | 0% randomly; 50% after `LAY` | Entered only after lying down; proceeds to `WAKE_UP` when its timer ends. | 15 seconds | ![Sleeping cat pose 2](assets/docs/states/sleep2.png) |
| Wake up (`WAKE_UP`) | 0% randomly; always after sleep | Plays the lying-down animation in reverse once, then returns to `IDLE`. | Until animation ends (about 0.96 seconds) | ![Cat waking up](assets/docs/states/wake_up.png) |
| Stretch (`STRETCH`) | 5% (weight 5) | Plays once, then returns to `IDLE`. | Until animation ends (about 1.56 seconds) | ![Stretching cat](assets/docs/states/stretch.png) |
| Meow (`MEOW`) | 5% (weight 5) | Includes a visual effect; no audio playback. | 1 second | ![Meowing cat](assets/docs/states/meow.png) |
| Scratch (`ITCH`) | 5% (weight 5) | No required preceding state or special follow-up transition. | 2 seconds | ![Scratching cat](assets/docs/states/itch.png) |
| Groom, pose 1 (`LICK1`) | 5% (weight 5) | No required preceding state or special follow-up transition. | 3 seconds | ![Grooming cat pose 1](assets/docs/states/lick1.png) |
| Groom, pose 2 (`LICK2`) | 5% (weight 5) | No required preceding state or special follow-up transition. | 3 seconds | ![Grooming cat pose 2](assets/docs/states/lick2.png) |

Timed states return to random selection when their duration ends, except sleep, which always leads to waking up. Random selection can select the current state again, extending the activity.

## Requirements

- Python with support for PySide6 and the Ollama Python package.
- A graphical desktop environment with system tray support.
- Ollama installed and running locally.
- The `qwen3:4b-instruct` model downloaded in Ollama.
- Enough memory and storage to run the model; response speed depends on your hardware.

The commands below use Windows PowerShell. The repository does not currently include a dependency lockfile or declare a minimum Python version.

## Installation and startup

Open a terminal in the project directory. Optionally create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the Python dependencies:

```powershell
python -m pip install PySide6 ollama
```

With Ollama installed, download the configured model:

```powershell
ollama pull qwen3:4b-instruct
```

Ensure Ollama is listening at `http://localhost:11434`. If its background service is not already running, start it in a separate terminal:

```powershell
ollama serve
```

Start the application from the project directory so its relative asset paths resolve correctly:

```powershell
python main.py
```

The cat initially appears near the bottom-right corner of the primary screen. After the dependencies and model have been downloaded, chat inference uses the local Ollama server and does not require an internet connection.

## Controls

| Action | Result |
| --- | --- |
| Hold the left mouse button and drag the cat | Move the pet |
| Double-click the cat with the left mouse button | Open or focus the chat window |
| Type a message and press Enter or click **Send** | Request a chatbot reply |
| Right-click the system tray icon and select **Quit** | Exit the application |

Only one chat request runs at a time. The message field and Send button are disabled while a reply is being generated. If a request fails, an error appears in the chat and the submitted text returns to the input field for retrying.

## Chatbot capabilities

The chatbot is prompted to act as a friendly desktop cat companion with concise, helpful answers and a playful personality. Its responses use the local model's knowledge and the messages supplied in the conversation.

| Capability | Current behavior |
| --- | --- |
| General conversation | Generates text answers using the local model |
| Conversation context | Receives previous messages, including history loaded from disk |
| Current time | No system clock lookup is connected |
| Current date | No current date or timezone is supplied automatically |
| Weather | No weather API or location lookup is connected |
| Internet search | No search engine or webpage fetching tool is connected |
| Desktop actions | No model tools are connected to control the computer or pet |

The model may still produce an answer about the time, date, weather, or recent events, but the application cannot verify it against live information. Mentioning a tool or claiming to have searched does not execute an action.

## Conversation storage

Chat history is stored as plain JSON in `conversation.json` at the project root. After a successful reply, the application saves user and assistant messages. The system prompt is excluded from the saved file.

Saved messages are loaded into the model context on startup, although the chat window does not redraw those older messages. There is currently no history trimming, summary system, or clear-history button. Long conversations can increase request size and processing time.

To reset the stored conversation, close the application and delete `conversation.json`. It will be recreated after a successful exchange. This file is excluded from Git by `.gitignore`.

## How it works

1. `main.py` creates the Qt application and displays the pet window.
2. `PetWindow` sets up the transparent window, mouse controls, movement timers, tray icon, and chat window.
3. `PetController` starts animations according to the selected behavior state.
4. `AnimationPlayer` extracts frames from sprite sheets, scales them, and mirrors them when the cat changes direction.
5. Timers select activities and move the pet. Lying down leads to a sleep state; waking up and stretching return it to idle.
6. Chat submissions run through `ReplyWorker`, which calls the local Ollama client and returns either a reply or an error to the interface.
7. Successful exchanges are saved to the local conversation file.

## Project structure

```text
desktop_pet/
|-- main.py                 # Application entry point
|-- README.md               # Project documentation
|-- .gitignore              # Excludes environments, caches, and local history
|-- assets/
|   |-- cat/                # Sprite sheets and meow visual effect
|   `-- kate.png            # Additional image asset
|-- src/
|   |-- window.py           # Pet window, movement, interactions, and tray menu
|   |-- animation.py        # Sprite loading, frame playback, and rendering
|   |-- controller.py       # Applies pet behavior states
|   |-- states.py           # PetState enumeration
|   |-- state_config.py     # Animation settings and behavior timing/weights
|   |-- chat_window.py      # Chat interface and background reply worker
|   |-- ai_client.py        # Local Ollama model requests
|   `-- memory.py           # Conversation persistence
`-- conversation.json      # Local chat history, created during use
```

## Configuration

Settings currently live in Python source files rather than a settings screen or environment variables.

| Setting | Location | Default / purpose |
| --- | --- | --- |
| Model name | `src/ai_client.py` | `qwen3:4b-instruct` |
| Ollama endpoint | `src/ai_client.py` | `http://localhost:11434` |
| Request timeout | `src/ai_client.py` | 60 seconds |
| Chat personality | `src/chat_window.py` | Friendly desktop cat system prompt |
| Behavior duration and selection weight | `src/state_config.py` | Controls how often activities occur and how long they last |
| Animation assets and frame timing | `src/state_config.py` | Sprite paths, frame counts, playback options, and effects |
| Movement speed | `src/state_config.py` | Per-state horizontal movement per timer tick |
| Pet scale | `src/window.py` | Scale factor of 3 |
| Conversation file | `src/memory.py` | `conversation.json` in the project root |

Behavior durations and animation frame durations are specified in milliseconds. Selection weights are relative weights, not percentages. Sleep and wake-up states are entered through transitions rather than direct random selection.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Missing `PySide6` or `ollama` module | Install dependencies using the same Python environment that runs `main.py` |
| Cannot connect to Ollama | Confirm the local server is running at the endpoint configured in `src/ai_client.py` |
| Model not found | Run `ollama pull qwen3:4b-instruct`, or configure a model you have installed |
| Slow replies or request timeout | Check available system resources and the configured model and timeout |
| Sprite sheet cannot be loaded | Launch from the project root and confirm the `assets/cat/` files are present |
| Startup fails while loading history | Check whether `conversation.json` contains valid JSON; move it aside to start with fresh history |

## Current limitations

Replies are displayed after generation completes; token streaming is disabled. Conversation history has no automatic size limit, and persistence assumes a valid, writable JSON file. The chatbot has no tool execution, live information services, or control over the pet's behavior. The meow feature is a visual animation; the application does not implement audio playback.
