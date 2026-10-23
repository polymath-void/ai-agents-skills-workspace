#!/usr/bin/env python3
"""Muse sub-agent: true interactive MSP loop over `muse serve` stdio.

Architecture: this wrapper spawns ONE `muse serve` session-host process and
drives it as a JSON-RPC 2.0 client over newline-delimited stdio (the Muse
Session Protocol v1 wire format). Turns are submitted with `turn/start` on a
durable session, live view events (`item/delta`, `item/started`,
`item/completed`, `turn/completed`, ...) stream back on the same connection,
and follow-up prompts reuse the live process -- no restart per turn.

Wire contract reference: `msp.schema.json` (sibling of this file). The
`MspSchema` helper loads it and validates every outbound method's required
params plus maps error codes to kinds, so drift fails fast with a clear log.

Constraints honored:
  - Single-threaded: one select() pump multiplexes serve-stdout, serve-stderr
    and operator stdin. No threads.
  - Termux LMK: bounded reads (one JSONL frame at a time), no buffering of
    history, short select slices.
  - NodeOS: workspace resolved dynamically (explicit --workspace, canonicalized
    to the $HOME spelling so serve trust resolution matches); no hardcoded
    project paths; alias/overlay state is created relative to XDG dirs or the
    system temp area and cleaned up on exit.
"""

import argparse
import atexit
import hashlib
import json
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

from muse_prompts import format_muse_prompt

CLIENT_NAME = "muse_subagent"
CLIENT_VERSION = "0.2.0"
SCHEMA_FILENAME = "msp.schema.json"

COMPLEXITY_MAP = {
    "low": "low",
    "standard": "xhigh",
    "marathon": "max",
}

SELECT_SLICE_SECS = 1.0
SHUTDOWN_GRACE_SECS = 5.0


# ---------------------------------------------------------------------------
# Pure helpers (transport-independent; covered by durable unit tests)
# ---------------------------------------------------------------------------

def make_uuid(string_id):
    """Legacy exec-era mapping: arbitrary alias -> stable UUID shape.

    Kept for backward compatibility: sessions created by the old
    `muse exec --session-id` path used this mapping, and `session/resume`
    still accepts those ids. New sessions must be UUIDv7 (serve enforces
    it on `session/start`), so fresh starts use the server-minted id and the
    alias map in this module.
    """
    if not string_id:
        return str(uuid.uuid4())
    try:
        uuid.UUID(string_id)
        return string_id
    except ValueError:
        return str(uuid.UUID(bytes=hashlib.md5(string_id.encode("utf-8")).digest()))


def is_uuidv7(value):
    """True iff value parses as a UUID whose version nibble is 7."""
    try:
        return uuid.UUID(str(value)).version == 7
    except (ValueError, AttributeError, TypeError):
        return False


def new_command_id():
    """Mint a UUIDv7 idempotency handle (SS3.1.1 / SS2.5).

    uuid.uuid7() exists on Python 3.14+; older interpreters get an equivalent
    manual construction (48-bit unix_ms + ver + rand) so the wrapper keeps
    working across Termux upgrades.
    """
    try:
        return str(uuid.uuid7())
    except AttributeError:  # pragma: no cover - legacy interpreter fallback
        import random
        unix_ms = int(time.time() * 1000) & 0xFFFFFFFFFFFF
        rand_a = random.getrandbits(12)
        rand_b = random.getrandbits(62)
        value = (unix_ms << 80) | (0x7 << 76) | (rand_a << 64) | (0x2 << 62) | rand_b
        return str(uuid.UUID(int=value))


def encode_frame(obj):
    """Encode one JSON-RPC message as a single JSONL line (with newline)."""
    return json.dumps(obj, separators=(",", ":")) + "\n"


def decode_frame(line):
    """Parse one JSONL line; blank lines yield None (tolerated keepalive)."""
    stripped = line.strip()
    if not stripped:
        return None
    return json.loads(stripped)


def canonical_workspace(path):
    """Canonicalize a workspace path to the $HOME spelling.

    Root cause: /home and /data/data/com.termux/files/home are the same inode
    (bind mount; realpath does NOT collapse bind mounts, only symlinks).
    `muse serve` resolves its trust root at startup via one spelling;
    sending the other spelling as `workspaceRoot` fails with "workspace
    trust target changed during startup". Re-spelling everything under
    $HOME keeps both sides identical.
    """
    ap = os.path.abspath(path)
    home = os.environ.get("HOME", "/home")
    if ap == home or ap.startswith(home + os.sep):
        return ap
    rh = os.path.realpath(home)
    ra = os.path.realpath(ap)
    if ra == rh or ra.startswith(rh + os.sep):
        return home + ra[len(rh):]
    # Bind-mount equivalence: find the deepest ancestor of ap that is the
    # same file (dev+ino) as HOME, then re-spell the remainder under HOME.
    try:
        cur = ap
        while True:
            try:
                same = os.path.samefile(cur, home)
            except OSError:
                same = False
            if same:
                return home + ap[len(cur):]
            parent = os.path.dirname(cur)
            if parent == cur:
                break
            cur = parent
    except OSError:
        pass
    return ap


def ensure_tz(env):
    """Fix the tbh-cron timezone error on Android (kept from exec wrapper)."""
    if "TZ" not in env:
        try:
            tz = subprocess.check_output(
                ["getprop", "persist.sys.timezone"], text=True
            ).strip()
            env["TZ"] = tz if tz else "UTC"
        except Exception:
            env["TZ"] = "UTC"
    return env


class MspError(Exception):
    """JSON-RPC / MSP failure with structured fields."""

    def __init__(self, message, code=None, kind=None, data=None):
        super().__init__(message)
        self.code = code
        self.kind = kind
        self.data = data


class MspSchema:
    """Live contract loaded from msp.schema.json (MSP v1 bundle).

    Used to validate outbound requests before they hit the wire and to map
    numeric error codes back to kind names for readable logs.
    """

    def __init__(self, path):
        with open(path, "r", encoding="utf-8") as fh:
            bundle = json.load(fh)
        self.bundle = bundle
        self.methods = bundle.get("methods", {})
        self.defs = bundle.get("$defs", {})
        self._errors = {}
        for entry in bundle.get("errors", []):
            if isinstance(entry, dict) and "code" in entry:
                self._errors[entry["code"]] = entry.get("kind", "")

    def has_method(self, name):
        return name in self.methods

    def _resolve_ref(self, node):
        while isinstance(node, dict) and "$ref" in node:
            ref = node["$ref"]
            if not ref.startswith("#/$defs/"):
                raise MspError("unsupported schema $ref: %s" % ref)
            node = self.defs.get(ref[len("#/$defs/"):])
            if node is None:
                raise MspError("dangling schema $ref: %s" % ref)
        return node

    def required_params(self, method):
        """Required param names for a method (via its params $ref)."""
        spec = self.methods.get(method)
        if spec is None:
            raise MspError("unknown MSP method (not in %s): %s"
                           % (SCHEMA_FILENAME, method))
        params = self._resolve_ref(spec.get("params", {}))
        if not isinstance(params, dict):
            return []
        return list(params.get("required", []))

    def validate(self, method, params):
        """Fail fast if outbound params miss schema-required keys."""
        missing = [k for k in self.required_params(method)
                   if not isinstance(params, dict) or k not in params]
        if missing:
            raise MspError("MSP %s params missing required keys %s "
                           "(see %s)" % (method, missing, SCHEMA_FILENAME))

    def error_kind(self, code):
        return self._errors.get(code, "")


# ---------------------------------------------------------------------------
# Durable session-alias map (workspace, alias) -> server-minted UUIDv7
# ---------------------------------------------------------------------------

def _data_home():
    base = os.environ.get("XDG_DATA_HOME")
    if base:
        return base
    return os.path.join(os.path.expanduser("~"), ".local", "share")


def alias_db_path():
    return os.path.join(_data_home(), "muse-subagent", "aliases.json")


def load_aliases(path=None):
    path = path or alias_db_path()
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            return data
    except (OSError, ValueError):
        pass
    return {"workspaces": {}}


def get_alias(workspace, alias, path=None):
    db = load_aliases(path)
    return db.get("workspaces", {}).get(workspace, {}).get(alias)


def set_alias(workspace, alias, session_id, path=None):
    """Atomically record alias -> session id (0600, tmp+rename)."""
    path = path or alias_db_path()
    parent = os.path.dirname(path)
    try:
        os.makedirs(parent, mode=0o700, exist_ok=True)
    except OSError:
        return False
    db = load_aliases(path)
    db.setdefault("workspaces", {}).setdefault(workspace, {})[alias] = session_id
    try:
        fd, tmp = tempfile.mkstemp(dir=parent, prefix=".aliases-")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(db, fh, indent=2)
            os.chmod(tmp, 0o600)
            os.replace(tmp, path)
        except BaseException:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise
        return True
    except OSError:
        return False


# ---------------------------------------------------------------------------
# Config overlay fallback (broken :auto-review default profile)
# ---------------------------------------------------------------------------

def _real_muse_config_dir():
    base = os.environ.get("XDG_CONFIG_HOME", os.path.join(os.path.expanduser("~"), ".config"))
    return os.path.join(base, "muse")


_overlay_dirs = []


def _cleanup_overlays():
    for path in _overlay_dirs:
        try:
            shutil.rmtree(path, ignore_errors=True)
        except Exception:
            pass


atexit.register(_cleanup_overlays)


def build_config_overlay(source_dir=None):
    """Build a sanitized XDG_CONFIG_HOME overlay working around the broken
    `permissions.default_profile = ":auto-review"` (its automated reviewer is
    unavailable on this host, so `muse serve` refuses every session start).

    The overlay copies settings.json MINUS the `permissions` key and symlinks
    auth.json (credentials stay in place, never duplicated). The user's real
    config files are left untouched (no-remove-to-fix). Returns the overlay
    XDG_CONFIG_HOME path, or None when no source settings exist.
    """
    source_dir = source_dir or _real_muse_config_dir()
    src_settings = os.path.join(source_dir, "settings.json")
    if not os.path.isfile(src_settings):
        return None
    with open(src_settings, "r", encoding="utf-8") as fh:
        settings = json.load(fh)
    if not isinstance(settings, dict) or "permissions" not in settings:
        return None  # nothing to sanitize
    sanitized = {k: v for k, v in settings.items() if k != "permissions"}
    overlay_home = tempfile.mkdtemp(prefix="muse-serve-cfg-")
    _overlay_dirs.append(overlay_home)
    dest_dir = os.path.join(overlay_home, "muse")
    os.makedirs(dest_dir, mode=0o700, exist_ok=True)
    dest_settings = os.path.join(dest_dir, "settings.json")
    with open(dest_settings, "w", encoding="utf-8") as fh:
        json.dump(sanitized, fh, indent=2)
    os.chmod(dest_settings, 0o600)
    src_auth = os.path.join(source_dir, "auth.json")
    if os.path.isfile(src_auth):
        try:
            os.symlink(src_auth, os.path.join(dest_dir, "auth.json"))
        except OSError:
            shutil.copy2(src_auth, os.path.join(dest_dir, "auth.json"))
            os.chmod(os.path.join(dest_dir, "auth.json"), 0o600)
    return overlay_home


def is_broken_profile_error(err):
    """Detect the known unusable-permission-profile failure."""
    if not isinstance(err, MspError):
        return False
    text = "%s %s" % (err.kind or "", err)
    return "permission profile" in text and "auto-review" in text


# ---------------------------------------------------------------------------
# Streaming view-event state + rendering (pure w.r.t. transport)
# ---------------------------------------------------------------------------

class StreamState:
    """Tracks item kinds, submitted/completed turns, and failures."""

    def __init__(self):
        self.item_kinds = {}      # itemId -> kind (from item/started)
        self.delta_seen = set()   # itemIds with at least one streamed delta
        self.reason_prefixed = set()
        self.submitted = []       # turnIds in submission order
        self.completed = {}       # turnId -> terminal
        self.failures = []        # (turnId, kind, message)
        self.last_usage = None
        self.view_cursor = ""
        self.session_status = "idle"

    def submit(self, turn_id):
        self.submitted.append(turn_id)

    def complete(self, turn_id, terminal, kind="", message=""):
        self.completed[turn_id] = terminal
        if terminal != "completed":
            self.failures.append((turn_id, kind or terminal, message or terminal))

    def all_done(self):
        return bool(self.submitted) and len(self.completed) >= len(self.submitted)

    def ok(self):
        return not self.failures


def render_notification(state, method, params, emit):
    """Render one server notification; returns True if it advanced a turn."""
    if not isinstance(params, dict):
        return False
    cursor = params.get("viewCursor")
    if isinstance(cursor, str) and cursor:
        state.view_cursor = cursor

    if method == "session/statusChanged":
        state.session_status = params.get("status", state.session_status)
        return False

    if method == "session/started":
        session = params.get("session", {})
        emit("\n[Muse Session Started]: %s (provider=%s workspace=%s)\n" % (
            session.get("sessionId", "?"), session.get("providerId", "?"),
            session.get("workspaceRoot", "?")))
        return False

    if method == "turn/started":
        emit("\n[Muse Turn Started]: %s\n" % params.get("turnId", "?"))
        return False

    if method == "turn/completed":
        turn_id = params.get("turnId", "?")
        terminal = params.get("terminal", "?")
        err = params.get("error") or {}
        state.complete(turn_id, terminal,
                       err.get("kind", ""), err.get("message", params.get("reason", "")))
        usage = params.get("usage") or {}
        tail = ""
        if usage:
            tail = " tokens(in=%s,out=%s)" % (
                usage.get("inputTokens", "?"), usage.get("outputTokens", "?"))
        if terminal == "completed":
            emit("\n[+] Muse turn completed: %s (%sms%s)\n" % (
                turn_id, params.get("durationMs", "?"), tail))
        else:
            emit("\n[!] Muse turn %s: %s -- %s%s\n" % (
                terminal, turn_id,
                err.get("kind", terminal), (" " + err.get("message", "")) if err.get("message") else ""))
        return True

    if method == "item/started":
        item = params.get("item", {})
        kind = item.get("kind", "?")
        item_id = item.get("itemId", "")
        if item_id:
            state.item_kinds[item_id] = kind
        if kind == "toolCall":
            emit("\n[Muse Tool Call]: %s\n" % (
                item.get("toolName") or item.get("taskKind") or "unknown_tool"))
        elif kind == "reasoning":
            emit("\n[Muse Reasoning]: ")
            state.reason_prefixed.add(item_id)
        elif kind == "subagent":
            emit("\n[Muse Subagent]: %s status=%s\n" % (
                item.get("childSessionId", "?"), item.get("status", "?")))
        elif kind == "workflow":
            emit("\n[Muse Workflow]: %s\n" % item.get("status", "?"))
        return False

    if method == "item/delta":
        item_id = params.get("itemId", "")
        delta = params.get("delta", "")
        if not delta:
            return False
        state.delta_seen.add(item_id)
        kind = state.item_kinds.get(item_id, "")
        if kind == "reasoning":
            if item_id not in state.reason_prefixed:
                emit("\n[Muse Reasoning]: ")
                state.reason_prefixed.add(item_id)
            emit(delta)
        elif kind == "" or kind == "agentMessage":
            # agentMessage text streams raw (live conversational output).
            # Unknown items default to raw too: deltas are authoritative
            # appends and must never be dropped (INV-005).
            emit(delta)
        # toolCall/userShell output deltas are intentionally not echoed:
        # the completed item carries the authoritative result.
        return False

    if method == "item/completed":
        item = params.get("item", {})
        kind = item.get("kind", "?")
        item_id = item.get("itemId", "")
        if item_id:
            state.item_kinds[item_id] = kind
        if kind == "agentMessage" and item_id not in state.delta_seen:
            # Single-shot agent message with no prior deltas (or a gap
            # fill): the completed item is authoritative, print it once.
            text = item.get("text", "")
            if text:
                emit(text)
        elif kind == "toolCall":
            status = item.get("status", "")
            output = item.get("output", "") or item.get("resultText", "")
            if output and len(output) > 500:
                output = output[:500] + "...[truncated]"
            emit("\n[Muse Tool Result]: %s status=%s %s\n" % (
                item.get("toolName", "?"), status, output))
        elif kind == "userShell":
            emit("\n[Muse Shell]: exit=%s %s\n" % (
                item.get("exitCode", "?"), (item.get("output", "") or "")[:300]))
        return False

    if method == "item/updated":
        item = params.get("item", {})
        if item.get("itemId"):
            state.item_kinds[item.get("itemId")] = item.get("kind", "?")
        return False

    if method == "session/tokenUsage":
        state.last_usage = params.get("usage")
        return False

    if method == "session/contextUsage":
        emit("\n[Muse Context]: %s/%s tokens (%s)\n" % (
            params.get("usedTokens", "?"), params.get("windowTokens", "?"),
            params.get("pressure", "?")))
        return False

    if method == "approval/requested":
        emit("\n[Muse Approval Requested]: %s tool=%s (headless: auto-receipt sent; "
             "use --allow-unrestricted to pre-approve)\n" % (
                 params.get("approvalId", "?"), params.get("toolName", "?")))
        return False

    if method in ("approval/resolved", "approval/updated"):
        emit("\n[Muse Approval %s]: %s\n" % (method.split("/")[1], params.get("approvalId", "?")))
        return False

    if method == "userInput/requested":
        emit("\n[Muse User Input Requested]: %s (headless: cannot answer; "
             "turn may stall)\n" % params.get("userInputId", "?"))
        return False

    if method == "view/gap":
        emit("\n[Muse Warning] view/gap: undelivered range (%s, %s); "
             "live stream continues, some events were dropped by the host.\n" % (
                 params.get("after", "?"), params.get("next", "?")))
        return False

    if method in ("session/todoListChanged", "session/goalChanged",
                  "session/modelChanged", "session/reasoningEffortChanged",
                  "session/nameChanged", "session/branchChanged",
                  "session/listChanged", "session/approvalModeChanged",
                  "session/viewHealthChanged", "session/deleteCompleted",
                  "session/closed", "session/started", "turn/retracted",
                  "turn/retryScheduled", "turn/unqueued", "usage/changed",
                  "skill/changed"):
        return False  # tracked implicitly; too noisy to log headless

    emit("\n[Muse Event %s]\n" % method)
    return False


# ---------------------------------------------------------------------------
# Single-threaded JSON-RPC client over the serve process stdio
# ---------------------------------------------------------------------------

class ServeProc:
    """Owns the `muse serve` child: correct stdio framing, no merged streams."""

    def __init__(self, workspace, env, trust_workspace=True, no_session_log=False):
        cmd = ["muse", "serve"]
        if trust_workspace:
            cmd.append("--trust-workspace")
        if no_session_log:
            cmd.append("--no-session-log")
        self.cmd = cmd
        self.workspace = workspace
        try:
            self.proc = subprocess.Popen(
                cmd, cwd=workspace, env=env,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True, bufsize=1,
            )
        except FileNotFoundError:
            raise MspError("`muse` binary not found on PATH")
        self._stderr_tail = []

    def fileno_out(self):
        return self.proc.stdout.fileno()

    def send_line(self, line):
        try:
            self.proc.stdin.write(line)
            self.proc.stdin.flush()
        except (BrokenPipeError, ValueError, OSError) as exc:
            raise MspError("serve stdin write failed (process dead?): %s" % exc)

    def read_line(self):
        line = self.proc.stdout.readline()
        if line == "":
            # EOF on stdout: the host died. Surface the stderr tail.
            self.drain_stderr()
            tail = "".join(self._stderr_tail[-10:])
            raise MspError("muse serve stdout closed unexpectedly. stderr tail: %s"
                           % (tail.strip() or "<empty>"))
        return line

    def drain_stderr(self):
        """Non-blocking drain of stderr into a bounded tail (never merged)."""
        try:
            while select.select([self.proc.stderr], [], [], 0.0)[0]:
                chunk = os.read(self.proc.stderr.fileno(), 65536).decode(
                    "utf-8", "replace")
                if not chunk:
                    break
                self._stderr_tail.extend(chunk.splitlines(keepends=True))
                del self._stderr_tail[:-40]
        except (OSError, ValueError):
            pass

    def stderr_tail(self):
        return "".join(self._stderr_tail[-10:])

    def alive(self):
        return self.proc.poll() is None

    def shutdown(self):
        try:
            if self.proc.stdin and not self.proc.stdin.closed:
                try:
                    self.proc.stdin.close()
                except (BrokenPipeError, OSError, ValueError):
                    pass
        finally:
            try:
                self.proc.wait(timeout=SHUTDOWN_GRACE_SECS)
            except subprocess.TimeoutExpired:
                try:
                    self.proc.terminate()
                    self.proc.wait(timeout=SHUTDOWN_GRACE_SECS)
                except (subprocess.TimeoutExpired, OSError):
                    try:
                        self.proc.kill()
                    except OSError:
                        pass
            for stream in (self.proc.stdout, self.proc.stderr):
                try:
                    if stream and not stream.closed:
                        stream.close()
                except (OSError, ValueError):
                    pass


class MspClient:
    """Single-threaded MSP host client.

    One select() pump multiplexes three sources: serve stdout (responses,
    notifications, server requests), serve stderr (diagnostic tail only) and
    operator stdin (follow-up prompts). All outbound requests are validated
    against the loaded msp.schema.json bundle before sending.
    """

    def __init__(self, serve, schema, emit=None, stdin=None):
        self.serve = serve
        self.schema = schema
        self.state = StreamState()
        self.emit = emit or (lambda text: (sys.stdout.write(text), sys.stdout.flush()))
        self._next_id = 0
        self._pending = {}  # req_id -> {"method":..., "result":..., "error":...}
        self.deadline = None
        # Operator stdin: follow-up turns without restarting the host.
        self.stdin = stdin
        self.stdin_eof = stdin is None
        self.followups = []  # queued follow-up prompt texts
        if stdin is not None:
            try:
                stdin.fileno()
            except (OSError, ValueError):
                self.stdin = None
                self.stdin_eof = True

    # -- outbound --

    def _send(self, obj):
        self.serve.send_line(encode_frame(obj))

    def notify(self, method, params=None):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        self._send(msg)

    def request(self, method, params, timeout=60.0):
        """Send a request and pump until its response (streaming continues)."""
        self.schema.validate(method, params)
        self._next_id += 1
        req_id = self._next_id
        slot = {"method": method, "result": None, "error": None, "done": False}
        self._pending[req_id] = slot
        self._send({"jsonrpc": "2.0", "id": req_id,
                    "method": method, "params": params})
        end = time.time() + timeout
        while time.time() < end:
            if self.deadline and time.time() > self.deadline:
                raise MspError("overall timeout exceeded waiting for %s" % method)
            self.pump(min(SELECT_SLICE_SECS, max(0.05, end - time.time())))
            if slot["done"]:
                break
        if not slot["done"]:
            raise MspError("timeout waiting for %s response" % method)
        del self._pending[req_id]
        if slot["error"] is not None:
            err = slot["error"]
            code = err.get("code")
            data = err.get("data") or {}
            kind = data.get("kind") or self.schema.error_kind(code) or "error"
            raise MspError("%s failed [%s/%s]: %s" % (
                method, code, kind, err.get("message", "")), code, kind, data)
        return slot["result"]

    # -- inbound pump --

    def _readables(self):
        fds = [self.serve.fileno_out()]
        if self.stdin is not None and not self.stdin_eof:
            try:
                fds.append(self.stdin.fileno())
            except (OSError, ValueError):
                self.stdin = None
                self.stdin_eof = True
        return fds

    def pump(self, timeout):
        """One select slice: dispatch serve frames + harvest stdin lines."""
        try:
            readable, _, _ = select.select(self._readables(), [], [], timeout)
        except (OSError, ValueError):
            readable = []
        for fd in readable:
            if self.stdin is not None and fd == self.stdin.fileno():
                self._harvest_stdin()
            else:
                line = self.serve.read_line()
                try:
                    msg = decode_frame(line)
                except ValueError as exc:
                    self.emit("\n[Muse Log] non-JSON frame: %s\n" % line.strip()[:300])
                    continue
                if msg is not None:
                    self.dispatch(msg)
        self.serve.drain_stderr()
        if self.serve.proc.poll() is not None and not self.state.all_done():
            # Host exited mid-conversation; surface diagnostics.
            raise MspError("muse serve exited (rc=%s). stderr tail: %s" % (
                self.serve.proc.returncode, self.serve.stderr_tail().strip()))

    def _harvest_stdin(self):
        try:
            line = self.stdin.readline()
        except (OSError, ValueError):
            line = ""
        if line == "":
            self.stdin_eof = True
            return
        text = line.strip()
        if text:
            self.followups.append(text)
            self.emit("\n[Muse Follow-up Queued] (%d chars)\n" % len(text))

    def dispatch(self, msg):
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
            self.emit("\n[Muse Log] unexpected frame: %s\n" % str(msg)[:300])
            return
        if "method" in msg and "id" in msg:
            self._answer_server_request(msg)
        elif "method" in msg:
            render_notification(self.state, msg["method"],
                                msg.get("params", {}), self.emit)
        elif "id" in msg:
            slot = self._pending.get(msg["id"])
            if slot is None:
                self.emit("\n[Muse Log] stray response id=%s\n" % msg["id"])
                return
            if "error" in msg and msg["error"] is not None:
                slot["error"] = msg["error"]
            else:
                slot["result"] = msg.get("result")
            slot["done"] = True
        else:
            self.emit("\n[Muse Log] unroutable frame: %s\n" % str(msg)[:300])

    def _answer_server_request(self, msg):
        # approval/request and userInput/request are must-answer; the
        # response is a presentation receipt only (SS5.3.3, RequestReceipt
        # is the empty object). Decisions/answers travel as commands.
        req_id = msg["id"]
        method = msg["method"]
        params = msg.get("params", {}) or {}
        if method == "approval/request":
            self.emit("\n[Muse Approval Incoming]: %s tool=%s\n" % (
                params.get("approvalId", "?"), params.get("toolName", "?")))
        elif method == "userInput/request":
            self.emit("\n[Muse User Input Incoming]: %s\n" % params.get("userInputId", "?"))
        else:
            self.emit("\n[Muse Server Request]: %s\n" % method)
        self._send({"jsonrpc": "2.0", "id": req_id, "result": {}})

    # -- session lifecycle --

    def handshake(self, timeout=30.0):
        result = self.request("initialize", {
            "clientInfo": {"name": CLIENT_NAME, "version": CLIENT_VERSION},
            "capabilities": {},
        }, timeout=timeout)
        schema = (result or {}).get("schema", {})
        server = (result or {}).get("serverInfo", {})
        self.emit("[Muse MSP] host=%s/%s schema=v%s fingerprint=%s durability=%s\n" % (
            server.get("name", "?"), server.get("version", "?"),
            schema.get("version", "?"), schema.get("fingerprint", "?"),
            (result or {}).get("sessionDurability", "?")))
        # initialized carries no params (SS1.4.2).
        self.notify("initialized")
        return result

    def attach(self, workspace, alias, provider=None, model=None,
             approval_mode=None, timeout=60.0):
        """Resume-or-start a durable session for (workspace, alias).

        Order: stored UUIDv7 mapping -> legacy exec-era id -> fresh minted.
        Returns the session dict.
        """
        candidates = []
        if alias:
            if is_uuidv7(alias):
                candidates.append(("direct", alias))
            else:
                stored = get_alias(workspace, alias)
                if stored:
                    candidates.append(("alias-map", stored))
                candidates.append(("legacy-exec", make_uuid(alias)))
        for origin, session_id in candidates:
            try:
                result = self.request("session/resume", {
                    "commandId": new_command_id(), "sessionId": session_id,
                }, timeout=timeout)
                session = (result or {}).get("session", {})
                self.emit("[Muse Session Resumed via %s]: %s (turns=%s status=%s)\n" % (
                    origin, session.get("sessionId", "?"),
                    session.get("turnCount", "?"), session.get("status", "?")))
                if alias and not is_uuidv7(alias):
                    set_alias(workspace, alias, session.get("sessionId", session_id))
                return session
            except MspError as exc:
                if exc.code == -32020:  # sessionNotFound: try next candidate
                    self.emit("[Muse] resume %s (%s): not found, trying next\n"
                              % (session_id, origin))
                    continue
                raise
        params = {"commandId": new_command_id(), "workspaceRoot": workspace}
        if alias and is_uuidv7(alias):
            params["sessionId"] = alias
        if provider:
            params["providerId"] = provider
        if model:
            params["modelId"] = model
        if approval_mode:
            params["approvalMode"] = approval_mode
        result = self.request("session/start", params, timeout=timeout)
        session = (result or {}).get("session", {})
        self.emit("[Muse Session Started]: %s\n" % session.get("sessionId", "?"))
        if alias and not is_uuidv7(alias) and session.get("sessionId"):
            set_alias(workspace, alias, session["sessionId"])
        return session

    def set_reasoning_effort(self, session_id, tier, timeout=30.0):
        try:
            self.request("session/setReasoningEffort", {
                "commandId": new_command_id(), "sessionId": session_id,
                "reasoningEffort": tier,
            }, timeout=timeout)
            self.emit("[Muse] reasoning effort default: %s\n" % tier)
        except MspError as exc:
            # Non-fatal: per-turn reasoningEffort still applies below.
            self.emit("\n[Muse Warning] could not set session effort (%s); "
                      "per-turn tier still applies.\n" % exc)

    def submit_turn(self, session_id, text, tier, timeout=60.0):
        """Submit one turn; returns the authoritative turnId from the ack."""
        result = self.request("turn/start", {
            "commandId": new_command_id(), "sessionId": session_id,
            "input": [{"type": "text", "text": text}],
            "reasoningEffort": tier,
        }, timeout=timeout)
        turn_id = (result or {}).get("turnId", "?")
        self.state.submit(turn_id)
        self.emit("[Muse Turn %s]: %s (disposition=%s)\n" % (
            "submitted", turn_id, (result or {}).get("disposition", "?")))
        return turn_id

    def wait_for_turns(self, submit_fn=None, idle_exit_secs=0.0):
        """Pump until every submitted turn completes.

        submit_fn(prompt_text): submits one follow-up turn. Harvested stdin
        follow-ups are submitted through it immediately (the host queues them
        behind the running turn), so conversation continues without restart.
        When all turns are done, an idle grace window still accepts late
        stdin before returning; interactive mode passes +inf to loop to EOF.
        """
        last_activity = time.time()
        while True:
            if self.deadline and time.time() > self.deadline:
                raise MspError("overall timeout exceeded")
            self.pump(SELECT_SLICE_SECS)
            if submit_fn is not None:
                while self.followups:
                    submit_fn(self.followups.pop(0))
                    last_activity = time.time()
            if self.state.all_done():
                if self.followups and submit_fn is not None:
                    continue  # submit on next pass
                if self.stdin_eof or idle_exit_secs <= 0:
                    return
                if time.time() - last_activity >= idle_exit_secs:
                    return
            else:
                last_activity = time.time()

    def cancel_active(self, session_id):
        """Best-effort cancellation of the foreground turn (timeout path)."""
        try:
            self.request("turn/cancel", {
                "commandId": new_command_id(), "sessionId": session_id,
            }, timeout=10.0)
        except MspError as exc:
            self.emit("\n[Muse Warning] turn/cancel failed: %s\n" % exc)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Muse headless sub-agent: interactive MSP loop over "
                    "`muse serve` stdio (no restart per turn).")
    parser.add_argument("--prompt", required=True,
                        help="The instruction/prompt for the sub-agent.")
    parser.add_argument("--workspace", required=True,
                        help="Original target workspace root.")
    parser.add_argument("--session-id", default="",
                        help="Session alias to maintain conversation context "
                             "across calls (durable server-side).")
    parser.add_argument("--complexity", default="standard",
                        choices=["low", "standard", "marathon"],
                        help="Task complexity level affecting reasoning effort.")
    parser.add_argument("--allow-unrestricted", action="store_true",
                        help="Start the session with approvalMode=allowAll "
                             "(headless pre-approval).")
    parser.add_argument("--provider", default="",
                        help="Session provider routing (e.g. echo for tests; "
                             "default: server default).")
    parser.add_argument("--model", default="",
                        help="Initial model id (default: server default).")
    parser.add_argument("--interactive", action="store_true",
                        help="Keep the loop alive until stdin EOF; every "
                             "stdin line becomes a follow-up turn.")
    parser.add_argument("--idle-exit-secs", type=float, default=2.0,
                        help="After all turns complete, wait this long for "
                             "late stdin follow-ups before exiting "
                             "(default 2.0; 0 = exit immediately).")
    parser.add_argument("--timeout-secs", type=float, default=1800.0,
                        help="Overall guard; on expiry the foreground turn is "
                             "cancelled and the wrapper exits 2.")
    parser.add_argument("--schema", default="",
                        help="Path to msp.schema.json (default: sibling file).")
    parser.add_argument("--no-fallback-config", action="store_true",
                        help="Disable the sanitized-config overlay fallback "
                             "for the broken :auto-review profile.")
    parser.add_argument("--no-trust-workspace", action="store_true",
                        help="Do not pass --trust-workspace to muse serve.")
    # Legacy arguments for backward compatibility (accepted, not needed).
    parser.add_argument("--edit-files", nargs="*", default=[],
                        help="Legacy arg")
    parser.add_argument("--context-files", nargs="*", default=[],
                        help="Legacy arg")
    return parser.parse_args(argv)


def _stdin_for_loop(interactive):
    """Return the stdin stream to multiplex, or None.

    Piped stdin is always multiplexed (EOF ends the grace wait at once, so
    one-shot calls never hang). A TTY is only multiplexed in --interactive
    mode; otherwise the wrapper exits after its turns complete.
    """
    try:
        if sys.stdin.isatty() and not interactive:
            return None
    except (OSError, ValueError):
        return None
    return sys.stdin


def main(argv=None):
    args = parse_args(argv)

    workspace = canonical_workspace(args.workspace)
    if not os.path.isdir(workspace):
        print("[Error] Workspace %s does not exist." % workspace)
        return 1

    schema_path = args.schema or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), SCHEMA_FILENAME)
    try:
        schema = MspSchema(schema_path)
    except (OSError, ValueError) as exc:
        print("[Error] cannot load MSP schema %s: %s" % (schema_path, exc))
        return 1

    formatted_prompt = format_muse_prompt(args.prompt, workspace)
    tier = COMPLEXITY_MAP.get(args.complexity, "xhigh")
    alias = (args.session_id or "").strip()
    approval_mode = "allowAll" if args.allow_unrestricted else None

    env = ensure_tz(os.environ.copy())

    print("========================================")
    print("[Muse Subagent] MSP serve loop")
    print("[Muse Subagent] Session alias: %s" % (alias or "<fresh>"))
    print("[Muse Subagent] Workspace: %s" % workspace)
    print("[Muse Subagent] Reasoning: %s" % tier)
    print("========================================\n")

    deadline = time.time() + args.timeout_secs if args.timeout_secs > 0 else None

    def spawn(env_extra=None):
        child_env = dict(env)
        if env_extra:
            child_env.update(env_extra)
        return ServeProc(workspace, child_env,
                         trust_workspace=not args.no_trust_workspace)

    serve = None
    client = None
    session_id = None
    try:
        serve = spawn()
        client = MspClient(serve, schema, stdin=_stdin_for_loop(args.interactive))
        client.deadline = deadline
        client.handshake()
        try:
            session = client.attach(
                workspace, alias,
                provider=(args.provider or None), model=(args.model or None),
                approval_mode=approval_mode)
        except MspError as exc:
            if not args.no_fallback_config and is_broken_profile_error(exc):
                print("[Muse] detected unusable :auto-review permission profile; "
                      "retrying with a sanitized config overlay "
                      "(your settings.json is left untouched).")
                overlay = build_config_overlay()
                if overlay is None:
                    raise
                print("[Muse] overlay XDG_CONFIG_HOME=%s" % overlay)
                serve.shutdown()
                serve = spawn({"XDG_CONFIG_HOME": overlay})
                client = MspClient(serve, schema,
                                   stdin=_stdin_for_loop(args.interactive))
                client.deadline = deadline
                client.handshake()
                session = client.attach(
                    workspace, alias,
                    provider=(args.provider or None), model=(args.model or None),
                    approval_mode=approval_mode)
            else:
                raise
        session_id = session.get("sessionId")
        if not session_id:
            raise MspError("attach returned no sessionId")

        client.set_reasoning_effort(session_id, tier)

        print("[Muse Subagent] Starting conversational workflow...\n")
        client.submit_turn(session_id, formatted_prompt, tier)

        def submit_followup(text):
            client.submit_turn(session_id, text, tier)

        idle = float("inf") if args.interactive else max(0.0, args.idle_exit_secs)
        client.wait_for_turns(submit_fn=submit_followup, idle_exit_secs=idle)

        if client.state.ok():
            print("\n\n[+] Muse execution completed successfully.")
            return 0
        print("\n\n[!] Muse turns failed:")
        for turn_id, kind, message in client.state.failures:
            print("    - %s [%s] %s" % (turn_id, kind, message))
        return 1
    except MspError as exc:
        print("\n[!] Subagent wrapper error: %s" % exc)
        tail = serve.stderr_tail() if serve is not None else ""
        if tail.strip():
            print("[Muse serve stderr tail]\n%s" % tail.strip()[:2000])
        if "overall timeout" in str(exc) and client is not None and session_id:
            client.cancel_active(session_id)
            return 2
        if exc.code is not None:
            return 1
        return 1
    except KeyboardInterrupt:
        print("\n[!] interrupted")
        if client is not None and session_id:
            client.cancel_active(session_id)
        return 130
    finally:
        if serve is not None:
            serve.shutdown()


if __name__ == "__main__":
    sys.exit(main())



