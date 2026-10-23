---
name: android-terminal-core
description: >-
  Architectural patterns, engineering runbooks, and implementation standards for
  rootless Android terminal emulators, Termux-compatible POSIX FHS containers,
  dynamic multi-repo package managers (VoidPkg), ELF binary patching (patchelf),
  real-time kernel directory inspection (/proc/<pid>/cwd), and multi-tab session management.
---

# Android Terminal Core & Linux Package Management Architecture

This skill provides comprehensive architectural guidance, concrete procedures, and failure prevention tactics for engineering and maintaining rootless terminal engines and package management systems on Android (such as VoidTerm and Termux).

---

## 1. Rootless Android POSIX Container Architecture

Android enforces strict application sandboxing under distinct Linux UIDs (e.g. `u0_a348`). Traditional Linux directories (`/bin`, `/usr/bin`, `/tmp`, `/etc`, `/var`) either do not exist or reside on read-only system partitions.

### The Standard Rootless FHS Mapping
A complete Linux FHS environment must be built entirely within the app's private internal storage directory:

```
$FILESDIR/
├── usr/
│   ├── bin/          # Dynamic & installed executable binaries (chmod 755)
│   ├── lib/          # Shared dynamic libraries (.so)
│   ├── etc/          # System configuration (resolv.conf, hosts, voidterm.json, pkg/repos.json)
│   ├── tmp/          # Sandboxed temporary files ($TMPDIR)
│   └── var/
│       └── pkg/      # Package databases, installed.list, index caches
└── home/             # User home directory ($HOME)
    ├── .bashrc       # Shell initialization & aliases
    └── storage/      # Storage bridge symlinks
        └── shared -> /storage/emulated/0 (Shared internal storage /sdcard)
```

### Essential Environment Variables
Every spawned shell or child process MUST be executed with these explicit environment variables:

```kotlin
env["HOME"] = "$filesDir/home"
env["PREFIX"] = "$filesDir/usr"
env["TMPDIR"] = "$filesDir/usr/tmp"
env["ENV"] = "$filesDir/home/.bashrc"
env["TERM"] = "xterm-256color"
env["SHELL"] = shellBinary
env["LD_LIBRARY_PATH"] = "$filesDir/usr/lib"
env["PATH"] = "$filesDir/usr/bin:/system/bin:/system/xbin"
```

> [!WARNING]
> Android's root filesystem `/tmp` is strictly read-only and permission-restricted for untrusted app UIDs. Attempting to write to `/tmp` returns `Permission denied`. Always set and export `TMPDIR="$PREFIX/tmp"`.

### Instant Coreutils via System Applet Linking
Do not force users to install packages just to run basic commands like `cat`, `ls`, `grep`, or `pwd`. On startup, deploy symlinks from `$PREFIX/bin/<applet>` targeting `/system/bin/<applet>` or `/system/bin/toybox`:
* **File & Text Ops**: `cat`, `ls`, `cp`, `mv`, `rm`, `mkdir`, `rmdir`, `touch`, `pwd`, `echo`, `chmod`, `grep`, `find`, `sed`, `awk`, `head`, `tail`, `wc`, `which`, `uname`, `whoami`, `date`, `tar`, `gzip`, `clear`.
* **Networking Ops**: `ifconfig`, `ip`, `ping`, `netstat`, `nc`, `traceroute`, `ipconfig` (wrapper script).

---

## 2. Linux Distribution Package Gap & Dynamic ELF Patching

### The Architectural Mismatch
Standard Linux distribution packages (`.deb`, `.rpm`, `.apk`, `pacman` packages) cannot execute on standard Android for two fundamental reasons:
1. **Dynamic Linker / Libc Mismatch**: Standard distributions compile against GNU C Library (`glibc`) with interpreter `/lib/ld-linux-aarch64.so.1` or Musl libc (`/lib/ld-musl-aarch64.so.1`). Android exclusively uses Bionic libc (`/system/bin/linker64` and `/system/lib64/libc.so`).
2. **Hardcoded FHS Paths**: Binaries have compiled-in paths pointing to `/usr/lib`, `/usr/share`, and `/etc` instead of Android's rootless `$PREFIX`.

### Solution: VoidPkg Engine with `patchelf`
The `VoidPkg` architecture downloads packages, extracts payloads, and dynamically rewrites ELF binaries at install time without recompilation:

```
                  ┌────────────────────────────────────────┐
                  │ 1. Download .deb / .apk / .tar.xz pkg   │
                  └───────────────────┬────────────────────┘
                                      │
                                      ▼
                  ┌────────────────────────────────────────┐
                  │ 2. Unpack binary payload to $PREFIX/   │
                  └───────────────────┬────────────────────┘
                                      │
                                      ▼
                  ┌────────────────────────────────────────┐
                  │ 3. Run patchelf on extracted ELF:      │
                  │    --set-rpath '$ORIGIN/../lib:$PREFIX/lib'
                  │    --set-interpreter <bionic_or_musl>  │
                  └───────────────────┬────────────────────┘
                                      │
                                      ▼
                  ┌────────────────────────────────────────┐
                  │ 4. Verify PT_RUNPATH with readelf      │
                  │    Execute under unprivileged UID      │
                  └────────────────────────────────────────┘
```

#### Safe Symlink Replacement Invariant
When installing packages or creating symlinks into `$PREFIX/bin`:
```python
# NEVER use open(target, 'w') or overwrite symlinks directly
if os.path.lexists(target):
    os.remove(target)  # Removes the symlink itself, does NOT follow into /system/
os.symlink(source, target)
```
Directly overwriting an existing symlink follows the link to the target (often in `/system/bin`), triggering a fatal `Read-only file system` error. Always unlink with `os.remove` first.

#### Anti-Bot Mirror Negotiation
Cloudflare CDN mirrors (e.g. `packages-cf.termux.dev`) block standard automated Python `urllib` user agents with HTTP 403 Forbidden. Always pass a customized user-agent:
```python
headers = {'User-Agent': 'VoidPkg/1.0 (Android; AArch64)'}
req = urllib.request.Request(url, headers=headers)
```

---

## 3. Process I/O, Pipe Buffering, and Terminal Prompting

### The Block-Buffering vs Line-Buffering Trap
* When an Android app launches a subprocess using `ProcessBuilder`, standard input and output connect via OS pipes, not a physical PTY.
* `libc` detects `isatty(fileno(stdout)) == 0` and switches stdout buffering from **line-buffered** to **4096-byte block-buffered**. Small outputs (like 50-byte `cat file.txt`) remain unflushed in the buffer until the process exits or 4KB is accumulated.

### The Interactive Shell (`-i`) Conflict
* When passing the interactive flag (`sh -i` or `bash -i`) over pipes, the shell attempts to render interactive prompts and echoes every typed character directly to `stderr`.
* If the terminal UI emulator captures `stderr` and appends it to the terminal screen while ALSO rendering an inline input prompt and echoing typed commands, the user sees a chaotic "triple-echo storm":
  ```
  voidterm:~$ cat test.txt         <-- Terminal UI local echo
  $ cat test.txt                   <-- Activity submission echo
  :/data/... $ cat test.txt        <-- Shell stderr interactive echo
  ```

### Recommended UI/Process Segregation Pattern
1. **Terminal UI Owns the Active Prompt**: TerminalSurfaceView maintains the visual prompt (`voidterm:~/storage$ `) and input history locally.
2. **Execute Cleanly Over Standard Streams**: Pipe commands into `process.outputStream.write("$command\n")` and immediately `flush()`.
3. **No Redundant Echoing in Submission Listeners**: Never append `$ command` manually in `onCommandSubmitted` if the terminal surface view already draws it.

---

## 4. Real-Time Directory Tracking via Kernel `/proc/<pid>/cwd`

Because directory changes (`cd`, `cd -`, `cd ..`) are shell builtins executed inside the running subprocess, the Android app process must observe kernel directory transitions dynamically.

### Dynamic Kernel Inspection
On Linux/Android, child processes update their working directory in the kernel process table. The parent process shares the app UID and has full permission to read the symlink `/proc/<child_pid>/cwd`:

```kotlin
fun getWorkingDir(): String {
    val proc = process ?: return lastWorkingDir
    val pid = getProcessPid(proc) ?: return lastWorkingDir
    return try {
        val cwdFile = File("/proc/$pid/cwd")
        if (cwdFile.exists()) {
            val realPath = cwdFile.canonicalPath
            lastWorkingDir = realPath
            realPath
        } else {
            lastWorkingDir
        }
    } catch (_: Exception) {
        lastWorkingDir
    }
}
```

### Universal Reflection Invariant for Process PID
> [!IMPORTANT]
> `Process.pid()` was introduced in Java 9 and added to Android API 34. Invoking `proc.pid()` directly in Kotlin/Java code causes compile-time failures (`Unresolved reference: pid`) when building with Android Gradle Plugin against standard API stubs or JVM 8/11 source targets. Always use universal reflective inspection:

```kotlin
fun getProcessPid(proc: Process): Int? {
    return try {
        // Standard Android runtime / OpenJDK field
        val field = proc.javaClass.getDeclaredField("pid")
        field.isAccessible = true
        field.getInt(proc)
    } catch (_: Exception) {
        try {
            // Java 9+ / Android API 34+ method via reflection
            val method = proc.javaClass.getMethod("pid")
            val res = method.invoke(proc)
            (res as? Number)?.toInt()
        } catch (_: Exception) {
            null
        }
    }
}
```

---

## 5. Multi-Tab Session Management & Toolbar Architecture

### Session Isolation Pattern
To support multiple tabs without memory leaks or process crosstalk:
* **`TabSession` Model**: Encapsulates `id`, `title`, isolated `LocalProcessSession`, dedicated `List<StyledText>` line buffer (bounded strictly to 1,000 lines), command history, and current scroll offset.
* **Persistent Service Lifecycle**: Manage sessions within a foreground `Service` (`TerminalService`). When the UI Activity pauses or rotates, active shell processes stay alive and continue executing background tasks.
* **Tab Switching Protocol**: On switch, persist current uncommitted input buffer, cursor position, and scroll offset into the exiting tab; load the entering tab's lines buffer, scroll position, and working directory prompt.

### Sticky Modifier Toolbar Architecture
When providing virtual keyboard shortcut bars (Row 1: actions/modifiers; Row 2: navigation/symbols):
* **Sticky State**: Single-tap activates sticky modifier (`isCtrlActive = !isCtrlActive`), rendering distinct visual badge highlight colors.
* **Control Character Translation**:
  * `CTRL + C` ➔ `handleCtrlC()` or `\u0003`
  * `CTRL + D` ➔ EOF / `exit`
  * `CTRL + L` ➔ `clearScreen()`
  * `CTRL + Z` ➔ `\u001A` (SIGTSTP)
  * `CTRL + A` / `CTRL + E` ➔ Home / End cursor repositioning
  * Generic `CTRL + [A-Z]` ➔ ASCII code `(char.uppercase().code - 64).toChar().toString()`
* **Clipboard Integration**:
  * `COPY`: Dump formatted terminal scrollback to `ClipboardManager.setPrimaryClip()`.
  * `PASTE`: Retrieve `primaryClip.getItemAt(0).text` and inject into `insertText()`.
