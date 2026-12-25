# REJA AI — Windows voice desktop assistant

REJA AI is an independent open-source desktop assistant for Windows 10/11 x64, evolved from GlidePilot. It is not affiliated with OpenAI or Google, and is not a 1:1 reproduction of Skydive. The app implements a genuine command-and-observation loop with a local voice interface and validated Windows tools. This is an early **v0.2.1 preview**, not a finished production-grade system.

## Beginner-friendly setup (Hinglish)

1. GitHub [Releases](../../releases) se latest **REJA_AI.exe** download karo. Python install karne ki zaroorat nahi hai. Executable unsigned hai; agar Windows security warning aaye to investigate karo, blindly bypass mat karo. SHA256SUMS.txt se integrity check kar sakte ho.
2. App open karo. Agar double-click association work na kare, PowerShell mein apne downloaded path ke hisaab se run karo:

   ```powershell
   & "$env:USERPROFILE\Downloads\REJA_AI.exe"
   ```
3. **LISTEN & RUN** dabao aur command bolo. No-key voice mode installed Windows English speech recognition par depend karta hai: “Open Notepad”, “Open Calculator”, “Open Paint”. Text opening commands arbitrary installed applications ko Start Menu/registry se match kar sakti hain; no match par app error dega.
4. Hindi, Hinglish, Bengali/Banglish aur general desktop tasks ke liye **Gemini** choose karo. Apni key [Google AI Studio](https://aistudio.google.com/apikey) se lo aur app mein enter karo, chat mein nahi. **Settings → Test connection / Refresh models** available model IDs list karta hai. Multimodal model choose karo (default: gemini-3.8-flash). Model audio/image capabilities separately verify karna zaroori hai.
5. Sharing checkbox enable karo only if you agree to transmit voice and current screen to the chosen provider. Close sensitive windows. Click Listen & Run and speak naturally (up to 12 seconds, stops after a short silence). Cloud recordings are held in RAM. The app does not save audio or frames on disk.
6. Try “Chrome kholo”, “YouTube kholo”, “Downloads ka latest MP4 dhundo”, “Desktop pe ek folder banao”, or “Screen par kya error aa raha hai?”. The local backend uses real Windows APIs; broader tasks require provider calls. Review exact file or input actions before approving.
7. Optional: enable continuous voice to listen again after the assistant finishes. Click Wake Word to activate local fixed-phrase listening (Hey Reja, Hello Reja, Reja, Hey Assistant) if an English speech recognizer is available. Listening is visible and opt-in; no boot-time auto-listen.
8. Stop at any time with **F8**, **Ctrl+Alt+Esc**, the Stop button, or the primary screen upper-left mouse corner. **Ctrl+Space** activates voice when idle. The application polls these specific combinations only; it does not record other keystrokes.
9. API key can be explicitly saved in Windows Credential Manager through Settings. Clear removes it. Preferences and optional task status history are stored locally in SQLite; the app never writes the API key to that DB.

## Implemented

- Voice-first panel, draggable floating launcher, speech transcript and visible task stage, optional Windows SAPI spoken replies, continuous sequential listening, fixed local wake phrases, text fallback.
- Gemini audio and image requests, OpenAI vision adapter, OpenRouter / OpenAI-compatible / local Ollama image-chat adapters; provider model list and per-provider credential. Some models reject JSON/image input; the app reports that as an error, and never silently forwards a key to another provider.
- Validated structured tool registry with installed-app discovery (Start Menu shortcuts and App Paths), window list/focus/minimize/maximize/restore, battery/RAM/storage, personal Known Folders, file list/search/latest, open document/folder, exclusive new folder/text creation, copy/rename, Recycle Bin, default browser navigation and Google/YouTube search.
- Native primary-display capture in memory, Unicode keyboard input, mouse click/double click/move/scroll, navigation keys, explicit action review, stale-screen and foreground checks. The model can combine tools over 18 bounded steps. Guide mode does not act; Assisted reviews state-changing actions; Automatic permits selected routine native app/window/folder actions but still reviews input, file writes, sharing and consequential operations. No arbitrary model-supplied code.
- Session follow-ups and approved local preference editor, optional metadata-only task history, copy response and save response as a new TXT. For Creator workflows ask the model to generate original title/description/keywords/hashtags. It can use the current screen when authorized; it does not auto-upload or spend generation credits.
- Local commands and system info without AI; model-required tasks fail clearly if provider access is unavailable. Exit cancels pending action execution; network requests can take up to their timeout.
- Portable EXE built in GitHub Actions; optional Inno Setup script when the builder has Inno Setup installed.

## What is not yet production-ready

The app does **not** implement a sustained live video/audio streaming connection, true full-duplex barge-in, custom wake words, selectable microphone/speaker devices, streaming voice activity/partial transcripts, native browser DOM/Playwright, accessibility-tree/OCR hybrid, automatic screen redaction, multi-monitor coordinates, drag/drop, all keyboard shortcuts, hardware audio-volume/brightness controls, full system tray/startup, or a complete setup wizard. Voice is bounded audio capture with simple local amplitude-based silence detection with an automatic observe-and-act sequence; continuous mode re-arms after completion, not a secret always-on recorder. Use the explicit Stop controls while it is speaking or operating; voice cancellation is recognized when listening. Voice output depends on installed Windows SAPI languages. Model capability discovery lists IDs and tests access but does not promise all modalities. Ollama requires a compatible local model already running; no models are automatically downloaded.

Browser tasks use the user's default browser and visual review, not hidden credentials or private browser files. No built-in Facebook/Instagram posting, credit purchase, or automated sign-in. File tools intentionally support only approved known personal folders and permitted file types, and refuse overwrite. Actual file read/recycle requires approval; there is no permanent-delete tool. Assistant can guide tasks not safely executable.

## Safety and privacy

- No screenshots/audio saved to disk by the app. Frames can contain private information: close sensitive windows before allowing provider transmission. Provider data policies apply. Gemini audio is captured for one explicitly activated command. OpenAI requests use store=false; this is not a guarantee of zero provider retention. Compatible custom endpoints are user-configured HTTPS or loopback HTTP. Do not use a provider you do not trust.
- Every model output is validated. External screen/file content is untrusted and cannot authorize actions. State-changing input and sensitive file actions require user review. No unrestricted shell execution, password extraction, security bypass, automatic publishing or payments.
- Local read and basic opening actions are small in scope. The agent is experimental: inspect each result and never approve unintended actions. Stale or changed screen causes the task to stop rather than blindly click.

## Developer setup

Python 3.11+ with included Tcl/Tk, Windows x64. Windows voice recording uses sounddevice/PortAudio (bundled in the portable EXE; source setup installs it). Run setup.bat, run.bat, diagnose.bat, build.bat from the repository folder. Build uses PyInstaller to bundle Python. If `iscc` is on PATH, the optional installer script creates REJA_AI_Setup.exe. Existing `glidepilot.py` entry remains for backward-compatible development; the portable application uses main.py.

```bash
python main.py --self-test
python -m unittest discover -s tests -v
python -m compileall main.py glidepilot.py reja
```

## Project layout

- main.py: entry point/diagnostics
- glidepilot.py: native automation, voice capture, AI execution loop and GUI
- reja/local.py: structured tool registry, native apps and bounded files
- reja/providers.py: compatible provider adapters and model discovery
- reja/settings.py: SQLite and secure Windows Credential Manager
- reja/speech.py: cancellable local speech output
- tests/: local and security tests
- installer/: optional Inno Setup configuration
- .github/workflows/: reproducible tests and Windows EXE release
- ACCEPTANCE.md: what was tested and what still needs manual integration

MIT license. The source code contains no real API key or personal account data.
