---
name: polymath-js-extester
description: Guide for testing Polymath JS Extensions natively using the real Android app engine.
---

# Polymath JS Extester Skill

This skill explains how to instantly test and debug JavaScript extensions built for the `polymath-filesystem` app directly from the Termux command line, without needing to manually copy files or interact with the Android UI.

## Overview
The `js-extester` tool acts as a bridge. It leverages Android Intents to send your local JS extension script path directly to the `polymath-filesystem` application's `JSTesterReceiver`. The app executes the script using its *real* `PolymathJSRuntime` (QuickJS) engine, capturing the result, console logs, and errors, and returning them directly to your terminal.

Because this uses the actual application environment, you have access to exactly what a real extension would have, including:
- Bound Globals: `process`, `os`, `fs`, `path`, `child_process`, `crypto`, `kernel`, `PolymathFS`, `PolymathUI`, `PolymathContextMenu`, etc.
- Native Android permissions and shell access handled by the app.

## Tool Location
The tester tool is located at `~/Projects/js-extester/extester`.

## Usage
Simply run the CLI tool and pass the absolute or relative path to the JS extension you want to test.

```bash
cd ~/Projects/js-extester
./extester /path/to/your/extension.js
```

### Example

Suppose you have an extension `my_extension.js`:

```javascript
// my_extension.js
console.log("Hello Polymath!");
PolymathUI.showToast("Test successful!");
console.log("Platform:", process.platform);
```

Execute it:
```bash
~/Projects/js-extester/extester my_extension.js
```

### Expected Output
The script will broadcast an intent to the `com.polymath.fs` app and wait for the app to write logs. You'll see:

```
[extester] Requesting execution from Polymath app...
[extester] Script: /data/data/com.termux/files/home/Projects/js-extester/my_extension.js
[extester] Waiting for logs...

--- Polymath Execution Output ---

[LOG] Hello Polymath!
[ALERT: Toast] Test successful!
[LOG] Platform: android

=== EXECUTION RESULT ===

---------------------------------
```

## How It Works
1. `extester` defines a temporary log file path (e.g., `/sdcard/polymath_tester_XXXX.log`).
2. `extester` runs `am broadcast` to send `com.polymath.fs.ACTION_TEST_SCRIPT` to the app.
3. The app's `JSTesterReceiver` receives the intent, reads the file, runs it in `PolymathJSRuntime`, and writes the logs to the requested log file.
4. `extester` tails the log file until it completes, prints it out, and cleans up the log file.

## Troubleshooting
- **No output / Timeout:** Ensure the `polymath-filesystem` app is installed and functioning. The app needs storage permissions.
- **File Not Found Errors in Output:** The script path must be readable by the Android app. `extester` uses `realpath` to get an absolute path, but if it's placed in a deeply restricted Termux dir that the Android app doesn't have access to, the app might fail to read it. (Note: Termux home is usually accessible to apps using libsu or root if the Polymath app is running with root access, otherwise place scripts in `/sdcard/` for testing).
