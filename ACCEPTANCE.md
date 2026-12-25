# REJA AI v0.2.0 acceptance matrix

This is an implementation milestone, not a declaration that every requirement in the 32-section specification is complete. Local portable tests passed (16 embedded + 11 module tests) on Python 3.12/Linux. CI tests Windows and Linux, and builds/tests the standalone executable. Check the associated GitHub Actions run for actual CI results. v0.1.1 was also manually started on the owner's Windows laptop and opened Notepad; that does not establish v0.2.0 microphone/API integration.

| Test | Status before Windows user verification |
| --- | --- |
| 01 Launch application | CI native GUI startup smoke test; interactive user confirmation pending |
| 02 Valid Gemini key | Adapter and payload implemented; live key required |
| 03 Detect microphone | WinMM/local recognition implemented; actual device test pending |
| 04 Understand Chrome kholo | Local intent unit test passed; voice test pending |
| 05 Open Chrome | App discovery/launch implemented; installed Windows app test pending |
| 06 Understand YouTube | Natural language or exact local opening; voice test pending |
| 07 YouTube navigation | Default-browser tool; interactive test pending |
| 08 Spoken search | Gemini audio + search tool; live test pending |
| 09 Open Notepad | Confirmed v0.1.1 on user's PC; v0.2.0 retest |
| 10 Dictated Unicode text | Validation tested; actual keyboard injection pending |
| 11 Create Desktop folder | Local folder creation test passed; Windows Known Folder integration pending |
| 12 Latest MP4 | Latest-file test passed; user Downloads verification pending |
| 13 Read screen text | Vision adapter; actual API test pending (no OCR fallback) |
| 14 Active window | Native window enumeration/frame checks; integration pending |
| 15 Explain visible error | Guide mode/vision; live test pending |
| 16 Change volume | Not implemented as dedicated tool |
| 17 Minimize/maximize | Native tool implemented; interactive test pending |
| 18 Multi-step voice | Bounded agent loop; end-to-end test pending |
| 19 Contextual follow-up | Session context implemented; live test pending |
| 20 Voice interruption during speech | Physical stop works by cancellation; voice barge-in NOT implemented |
| 21 Stop automation | Cancellation unit test passed; Windows emergency hotkey verification pending |
| 22 Invalid API key | Error handling present; live invalid-key test pending |
| 23 Network disconnected | Provider connection errors handled; integration pending |
| 24 Memory | SQLite preference/task tests passed; Windows credential storage manual test pending |
| 25 Prevent unauthorized destructive action | Schema, unsafe paths and overwrite tests passed; security review needed |
| 26 Confirm deletion | Recycle Bin tool explicit approval; interactive test pending |
| 27 No secrets in logs | Preference secret-name/value guards tested; do not place secrets on screen |
| 28 DPI | Primary display DPI awareness and bounds validation; multi-monitor and scaling testing pending |
| 29 Clean exit | Cancellation implemented; interactive process inspection pending |
| 30 Packaged clean Windows | CI packaged self-tests and GUI smoke; end-user retest pending |

## Manual smoke sequence

1. Run REJA_AI.exe, verify panel and floating launcher.
2. Test local voice “Open Notepad”. If local English recognition is unavailable, use text or enter a Gemini API key and consent.
3. With Gemini, speak “Chrome kholo”, confirm intended app if requested, and verify Chrome. Then say “YouTube pe AI video editing search karo.”
4. Test a non-sensitive scratch folder creation and latest-file discovery.
5. Use Screen Guide on a harmless window; verify no clicks occur.
6. Start and stop listening/automation with F8. Test credentials in Windows Credential Manager only after confirming the provider.
7. Disable sharing; ensure no new screen or audio requests can start.
8. Test an invalid API key, then remove it. Verify no key appears in task history.
9. Test on 100% and 125% DPI, compare click locations and use review gates.
10. Close the app; check Task Manager for leftover processes.

Never test deletion on important files. Never enter secrets in the task box. Do not claim all scenarios passed until actual tests are recorded.
