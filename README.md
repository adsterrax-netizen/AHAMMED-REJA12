# GlidePilot

A lightweight, open-source Windows desktop assistant experiment inspired by command-driven computer control. It is an independent project, not OpenAI Skydive and not affiliated with OpenAI.

## Quick start: portable Windows voice version

Download the latest **GlidePilot.exe** from [Releases](../../releases). No Python installation is needed for the portable x64 build. Open it by double-clicking or run it from PowerShell. If Windows flags an unsigned program, investigate the warning before proceeding.

Click **LISTEN & RUN**, speak, and the app starts the recognized command automatically. With no API key, the installed Windows English speech recognizer supports Open Notepad, Open Calculator, Open Paint, and Stop. With a Gemini API key and explicit sharing consent, the app records one eight-second command into memory, transcribes using Gemini (supports Hindi/Hinglish depending on model), then executes approved desktop steps using its image understanding. Its microphone stops after each command; there is no always-listening background service. Use Stop, F8, or the top-left corner when needed. General desktop inputs still require review; voice does not bypass approvals.

Choose **Gemini** (default: `gemini-3.8-flash`) or **OpenAI** for screen understanding; use an API key from that provider. Obtain your own Gemini key from https://aistudio.google.com/apikey, and enter it directly in the app—not in chat or source code. API billing and free-tier availability depend on your account. Gemini speech recordings and screen frames are transmitted only with consent; they are never saved to disk by the app.

## What it does

* Accepts typed or spoken commands directly via the Listen & Run button.
* Opens Notepad, Calculator, or Paint locally by command, without an API key.
* In AI mode, automatically captures the current primary display in memory, asks a vision model for the next step, runs approved actions, and re-observes the display.
* Supports pointer movement, clicks, scrolling, Unicode text entry, basic navigation keys, and launching three built-in apps. Sensitive operations are outside its intended scope. General input actions require explicit review, rather than trusting a model’s risk classification.
* Stops with F8, the top-left mouse-corner failsafe, the Stop button while visible, or after 12 steps. Stale target windows and changed screens during review halt execution.

This is a **screen-observe-act loop**, not continuous video streaming, full-duplex voice, or a speed-equivalent implementation of Skydive.

## Run on Windows 10/11

1. Install Python 3.10+ from https://www.python.org/downloads/windows/ with Tcl/Tk support (included in the regular installer).
2. Download `glidepilot.py` and run it with Python. No pip dependencies are necessary. If Python is associated with the file, double-click; otherwise open Command Prompt in its folder and run:

   ```bat
   py -3 glidepilot.py
   ```

   Or double-click `launch.cmd` if you downloaded the whole repository.
3. Try **Open Notepad** and click **Run Command**. No API key or internet connection is needed for the three built-in launch commands.
4. For natural-language control of arbitrary visible apps, configure an OpenAI API key, select an image-capable model available to your account (default: `gpt-6.1-terra`), and explicitly allow temporary screen frames to be sent to OpenAI. ChatGPT subscriptions do not include API usage. API billing is separate.
5. For voice input, focus the command field and press **Win + H** to use Windows voice typing if supported, then click Run Command.
6. During the task, do not touch the keyboard or mouse unless stopping. Review the proposed actions. Stop with **F8** or move the pointer into the upper-left corner. Do not approve a harmful or unexpected action.

## Privacy and safety

Only the primary display is captured, and only during an AI task. Frames are stored in memory, not written to disk. Close sensitive windows before enabling screen sharing. Frames and the task text are sent over HTTPS to the selected provider. With Gemini voice, a short microphone recording is also transmitted to Gemini after consent. OpenAI requests use `store: false`, which does not guarantee zero provider retention. The app does not save the API key, upload files, run arbitrary scripts, or bind a network server. Session logs are in memory only. Do not use general AI mode on passwords, payment pages, health records, remote desktops, or sensitive account settings.

Model outputs are untrusted: an allowlisted action schema, coordinate/size validation, bounded action count, visible review for clicks/typing/keys, foreground verification, stop control and stale-frame checks reduce risk, but cannot guarantee safety. Only run it on a computer you are authorized to control. It will not bypass Windows UAC or elevated/secure desktop protections. The local app commands use allowlisted Windows executables, without a shell.

## Testing

```bash
python glidepilot.py --self-test
python -m py_compile glidepilot.py
```

The 15 portable tests cover action validation, blocked operations, local commands, safe-auto policy, PNG encoding, API payload format, and response handling. The initial 12 tests passed on Python 3.12 on Windows and Linux; the v0.1.2 workflow tests the updated version. Native screen capture, microphone capture, voice recognition, input injection, and live provider calls require interactive Windows/account testing. No API keys were used for the tests. The GitHub Actions workflow runs these tests on Windows and Linux, without network model calls.

Official API references:
- https://developers.openai.com/api/docs/models/gpt-6.1-terra
- https://developers.openai.com/api/docs/guides/images-vision
- https://developers.openai.com/api/docs/guides/structured-outputs

Gemini references:
- https://aistudio.google.com/docs/models/gemini-3.8-flash
- https://aistudio.google.com/docs/audio
- https://aistudio.google.com/api-reference/generate-content

MIT License. Contributions and Windows test reports welcome.

