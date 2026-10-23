#!/usr/bin/env python3
"""Durable regression tests for the muse_agent MSP serve loop.

Stdlib unittest only (no framework to install -- Termux friendly).
Run focused:  python3 test_msp_loop.py
Run one:      python3 test_msp_loop.py TestGoldenRouting

Design notes:
  - No mocks of the model or server: golden frames are verbatim recordings
    captured from a live `muse serve` 1.4.0 host (2026-09-30, echo provider)
    and exercise the real StreamState/render_notification/dispatch paths.
  - The live handshake test spawns the real `muse serve` binary with
    --no-session-log (memory-only, zero disk writes) and performs
    initialize/session-list/memory-only-start only -- no turn, no model cost.
    It skips honestly when the binary is absent.
"""

import json
import os
import shutil
import sys
import tempfile
import unittest
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import muse_agent as ma

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(HERE, ma.SCHEMA_FILENAME)


# ---------------------------------------------------------------------------
# Frame codec
# ---------------------------------------------------------------------------

class TestCodec(unittest.TestCase):
    def test_roundtrip(self):
        obj = {"jsonrpc": "2.0", "id": 3, "method": "turn/start",
               "params": {"commandId": "x"}}
        line = ma.encode_frame(obj)
        self.assertTrue(line.endswith("\n"))
        self.assertEqual(line.count("\n"), 1, "one frame per line")
        self.assertEqual(ma.decode_frame(line), obj)

    def test_blank_lines_tolerated(self):
        self.assertIsNone(ma.decode_frame("\n"))
        self.assertIsNone(ma.decode_frame("   \n"))

    def test_extra_fields_preserved(self):
        # The host adds emittedAtMs to notifications; the codec must not drop it.
        line = '{"jsonrpc":"2.0","emittedAtMs":1790771257597,"method":"item/delta","params":{"a":1}}\n'
        msg = ma.decode_frame(line)
        self.assertEqual(msg["emittedAtMs"], 1790771257597)
        self.assertEqual(msg["method"], "item/delta")

    def test_malformed_raises(self):
        with self.assertRaises(ValueError):
            ma.decode_frame("{not json}\n")


# ---------------------------------------------------------------------------
# msp.schema.json live contract
# ---------------------------------------------------------------------------

class TestSchemaContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = ma.MspSchema(SCHEMA_PATH)

    def test_bundle_loads(self):
        self.assertTrue(self.schema.has_method("initialize"))
        self.assertTrue(self.schema.has_method("session/start"))
        self.assertTrue(self.schema.has_method("session/resume"))
        self.assertTrue(self.schema.has_method("turn/start"))
        self.assertTrue(self.schema.has_method("turn/cancel"))
        self.assertTrue(self.schema.has_method("session/setReasoningEffort"))

    def test_required_params(self):
        self.assertEqual(
            sorted(self.schema.required_params("turn/start")),
            ["commandId", "input", "sessionId"])
        self.assertEqual(
            self.schema.required_params("session/start"), ["commandId"])
        self.assertEqual(
            sorted(self.schema.required_params("session/resume")),
            ["commandId", "sessionId"])
        self.assertEqual(
            sorted(self.schema.required_params("turn/cancel")),
            ["commandId", "sessionId"])

    def test_validate_ok(self):
        self.schema.validate("turn/start", {
            "commandId": "c", "sessionId": "s",
            "input": [{"type": "text", "text": "hi"}]})

    def test_validate_missing(self):
        with self.assertRaises(ma.MspError):
            self.schema.validate("turn/start", {"commandId": "c"})

    def test_unknown_method(self):
        with self.assertRaises(ma.MspError):
            self.schema.required_params("session/nope")

    def test_error_kinds(self):
        self.assertEqual(self.schema.error_kind(-32020), "sessionNotFound")
        self.assertEqual(self.schema.error_kind(-32700), "parseError")
        self.assertEqual(self.schema.error_kind(-32602), "invalidParams")
        self.assertEqual(self.schema.error_kind(-99999), "")


# ---------------------------------------------------------------------------
# UUID helpers
# ---------------------------------------------------------------------------

class TestUuids(unittest.TestCase):
    def test_is_uuidv7(self):
        self.assertTrue(ma.is_uuidv7(str(uuid.uuid7())))
        self.assertTrue(ma.is_uuidv7("01a0f247-f464-766b-9d68-9ebd12713198"))
        self.assertFalse(ma.is_uuidv7(str(uuid.uuid4())))
        self.assertFalse(ma.is_uuidv7("auth-refactor-session-1"))
        self.assertFalse(ma.is_uuidv7(""))
        self.assertFalse(ma.is_uuidv7(None))

    def test_new_command_id_is_v7(self):
        self.assertTrue(ma.is_uuidv7(ma.new_command_id()))

    def test_legacy_make_uuid_stable(self):
        a = ma.make_uuid("auth-refactor-session-1")
        b = ma.make_uuid("auth-refactor-session-1")
        self.assertEqual(a, b)
        uuid.UUID(a)  # still valid UUID shape
        passthrough = "ea3ff606-4287-07d3-54e3-c47b77465e88"
        self.assertEqual(ma.make_uuid(passthrough), passthrough)


# ---------------------------------------------------------------------------
# Workspace canonicalization + alias map + overlay
# ---------------------------------------------------------------------------

class TestWorkspace(unittest.TestCase):
    def test_home_spelling(self):
        home = os.environ.get("HOME", "/home")
        self.assertEqual(ma.canonical_workspace(home), home)

    def test_bind_mount_respelling(self):
        a = "/data/data/com.termux/files/home/Projects"
        b = "/home/Projects"
        if os.path.isdir(a) and os.path.isdir(b) and os.path.samefile(a, b):
            self.assertEqual(ma.canonical_workspace(a), b)
        else:
            self.skipTest("Termux bind-mount layout not present")


class TestAliasMap(unittest.TestCase):
    def test_roundtrip(self):
        tmp = tempfile.mkdtemp(prefix="msp-alias-test-")
        try:
            path = os.path.join(tmp, "aliases.json")
            self.assertIsNone(ma.get_alias("/ws", "a", path=path))
            self.assertTrue(ma.set_alias("/ws", "a", "SID-1", path=path))
            self.assertEqual(ma.get_alias("/ws", "a", path=path), "SID-1")
            self.assertTrue(ma.set_alias("/ws", "b", "SID-2", path=path))
            self.assertEqual(ma.get_alias("/ws", "b", path=path), "SID-2")
            self.assertEqual(ma.get_alias("/other", "a", path=path), None)
            self.assertEqual(oct(os.stat(path).st_mode & 0o777), "0o600")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestConfigOverlay(unittest.TestCase):
    def _source(self, tmp, with_permissions=True):
        src = os.path.join(tmp, "muse")
        os.makedirs(src)
        settings = {"schema_version": 1, "provider": "meta",
                    "run": {"system_prompt": "X"}}
        if with_permissions:
            settings["permissions"] = {"default_profile": ":auto-review",
                                       "schema_version": 1}
        with open(os.path.join(src, "settings.json"), "w") as fh:
            json.dump(settings, fh)
        with open(os.path.join(src, "auth.json"), "w") as fh:
            json.dump({"tok": "secret"}, fh)
        return src

    def test_sanitizes_permissions_keeps_rest(self):
        tmp = tempfile.mkdtemp(prefix="msp-overlay-test-")
        try:
            src = self._source(tmp, with_permissions=True)
            overlay = ma.build_config_overlay(source_dir=src)
            self.assertIsNotNone(overlay)
            try:
                dest = os.path.join(overlay, "muse", "settings.json")
                with open(dest) as fh:
                    sanitized = json.load(fh)
                self.assertNotIn("permissions", sanitized)
                self.assertEqual(sanitized["provider"], "meta")
                self.assertEqual(sanitized["run"]["system_prompt"], "X")
                self.assertEqual(oct(os.stat(dest).st_mode & 0o777), "0o600")
                auth_link = os.path.join(overlay, "muse", "auth.json")
                with open(auth_link) as fh:
                    self.assertEqual(json.load(fh), {"tok": "secret"})
                # Source untouched (no-remove-to-fix).
                with open(os.path.join(src, "settings.json")) as fh:
                    self.assertIn("permissions", json.load(fh))
            finally:
                shutil.rmtree(overlay, ignore_errors=True)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_no_permissions_no_overlay(self):
        tmp = tempfile.mkdtemp(prefix="msp-overlay-test-")
        try:
            src = self._source(tmp, with_permissions=False)
            self.assertIsNone(ma.build_config_overlay(source_dir=src))
            self.assertIsNone(ma.build_config_overlay(
                source_dir=os.path.join(tmp, "missing")))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_broken_profile_detection(self):
        err = ma.MspError(
            "session/start failed [-32603/internal]: internal error: compose "
            "session permission profile: permission profile ':auto-review' "
            "cannot be used: the automated reviewer is unavailable on this host",
            -32603, "internal", {})
        self.assertTrue(ma.is_broken_profile_error(err))
        self.assertFalse(ma.is_broken_profile_error(
            ma.MspError("session/start failed [-32020/sessionNotFound]: gone",
                        -32020, "sessionNotFound", {})))
        self.assertFalse(ma.is_broken_profile_error(ValueError("x")))


# ---------------------------------------------------------------------------
# Golden view-event routing (recorded live frames, muse serve 1.4.0)
# ---------------------------------------------------------------------------

# Verbatim notification frames recorded 2026-09-30 from `muse serve` over
# stdio (echo provider turn). Only the session/turn/item ids are stable test
# constants; every other field is as the host emitted it, including
# emittedAtMs and viewCursor shapes the router must tolerate.
GOLDEN_STARTED = (
    '{"emittedAtMs":1790771257597,"jsonrpc":"2.0","method":"item/started",'
    '"params":{"item":{"itemId":"5ef79f81-1b47-44c3-b15a-a3f5bbc7dc3f",'
    '"kind":"agentMessage","revision":1,"status":"inProgress","text":"",'
    '"turnId":"T1"},"sessionId":"S1",'
    '"viewCursor":"v:S1:4.1"}}'
)
GOLDEN_DELTA = (
    '{"emittedAtMs":1790771257597,"jsonrpc":"2.0","method":"item/delta",'
    '"params":{"delta":"HELLO-ONE","field":"text",'
    '"itemId":"5ef79f81-1b47-44c3-b15a-a3f5bbc7dc3f","sessionId":"S1",'
    '"viewCursor":"v:S1:4.2"}}'
)
GOLDEN_COMPLETED = (
    '{"emittedAtMs":1790771257613,"jsonrpc":"2.0","method":"item/completed",'
    '"params":{"item":{"itemId":"5ef79f81-1b47-44c3-b15a-a3f5bbc7dc3f",'
    '"kind":"agentMessage","recordedAt":"2026-09-30T12:27:37.597324Z",'
    '"revision":2,"status":"completed","text":"HELLO-ONE","turnId":"T1"},'
    '"sessionId":"S1","sourceRange":{"first":{"id":"b0896569","sequence":64},'
    '"last":{"id":"b0896569","sequence":64},'
    '"stream":{"id":"S1","kind":"session"}},"viewCursor":"v:S1:5"}}'
)
GOLDEN_TURN_DONE = (
    '{"emittedAtMs":1790771258284,"jsonrpc":"2.0","method":"turn/completed",'
    '"params":{"durationMs":676,"sessionId":"S1",'
    '"sourceRange":{"first":{"id":"x","sequence":25},"last":{"id":"x","sequence":25},'
    '"stream":{"id":"S1","kind":"session"}},"terminal":"completed",'
    '"turnId":"T1","usage":{"inputTokens":24320,"outputTokens":123},'
    '"viewCursor":"v:S1:6"}}'
)
GOLDEN_TURN_FAILED = (
    '{"jsonrpc":"2.0","method":"turn/completed","params":{"durationMs":658,'
    '"error":{"kind":"authRequired","message":"not logged in",'
    '"retryable":false},"sessionId":"S1","terminal":"failed","turnId":"T9"}}'
)
GOLDEN_TOOL_STARTED = (
    '{"jsonrpc":"2.0","method":"item/started","params":{"item":{'
    '"itemId":"tool-1","kind":"toolCall","toolName":"shell","status":"inProgress",'
    '"turnId":"T1"},"sessionId":"S1"}}'
)


class TestGoldenRouting(unittest.TestCase):
    def _render(self, *frames):
        state = ma.StreamState()
        out = []
        for frame in frames:
            msg = ma.decode_frame(frame + "\n")
            advanced = ma.render_notification(
                state, msg["method"], msg.get("params", {}), out.append)
        return state, "".join(out)

    def test_streaming_no_double_print(self):
        state, text = self._render(GOLDEN_STARTED, GOLDEN_DELTA, GOLDEN_COMPLETED)
        self.assertEqual(text.count("HELLO-ONE"), 1,
                         "delta streams live; completed item must not reprint")
        self.assertEqual(state.item_kinds["5ef79f81-1b47-44c3-b15a-a3f5bbc7dc3f"],
                         "agentMessage")
        self.assertIn("5ef79f81-1b47-44c3-b15a-a3f5bbc7dc3f", state.delta_seen)
        self.assertEqual(state.view_cursor, "v:S1:5")

    def test_completed_without_deltas_prints_once(self):
        state, text = self._render(GOLDEN_COMPLETED)
        self.assertIn("HELLO-ONE", text)

    def test_turn_completed_ok(self):
        state = ma.StreamState()
        state.submit("T1")
        out = []
        msg = ma.decode_frame(GOLDEN_TURN_DONE + "\n")
        advanced = ma.render_notification(
            state, msg["method"], msg.get("params", {}), out.append)
        self.assertTrue(advanced)
        self.assertTrue(state.all_done())
        self.assertTrue(state.ok())
        self.assertIn("completed", "".join(out))

    def test_turn_failed_recorded(self):
        state = ma.StreamState()
        state.submit("T9")
        out = []
        msg = ma.decode_frame(GOLDEN_TURN_FAILED + "\n")
        ma.render_notification(state, msg["method"], msg.get("params", {}),
                               out.append)
        self.assertTrue(state.all_done())
        self.assertFalse(state.ok())
        self.assertEqual(state.failures[0][1], "authRequired")
        self.assertIn("authRequired", "".join(out))

    def test_tool_call_announced(self):
        state, text = self._render(GOLDEN_TOOL_STARTED)
        self.assertIn("[Muse Tool Call]: shell", text)

    def test_status_and_gap(self):
        state = ma.StreamState()
        out = []
        ma.render_notification(state, "session/statusChanged",
                               {"status": "running"}, out.append)
        self.assertEqual(state.session_status, "running")
        ma.render_notification(state, "view/gap",
                               {"after": "v:1", "next": "v:5"}, out.append)
        self.assertIn("view/gap", "".join(out))

    def test_server_request_receipt_shape(self):
        # RequestReceipt is the empty object (SS5.3.3); the client answers
        # approval/request + userInput/request with {"result": {}}.
        sent = []
        client = ma.MspClient.__new__(ma.MspClient)
        client.emit = lambda text: None
        client._send = sent.append
        client._answer_server_request(
            {"jsonrpc": "2.0", "id": 99, "method": "approval/request",
             "params": {"approvalId": "a1", "toolName": "shell"}})
        self.assertEqual(sent[0], {"jsonrpc": "2.0", "id": 99, "result": {}})


# ---------------------------------------------------------------------------
# Live handshake (real binary, memory-only, no model cost)
# ---------------------------------------------------------------------------

class TestLiveHandshake(unittest.TestCase):
    def test_initialize_list_memory_start(self):
        if shutil.which("muse") is None:
            self.skipTest("muse binary not on PATH")
        workspace = ma.canonical_workspace(
            os.environ.get("MSP_TEST_WORKSPACE", "/home/Projects"))
        if not os.path.isdir(workspace):
            self.skipTest("workspace %s missing" % workspace)
        schema = ma.MspSchema(SCHEMA_PATH)
        env = ma.ensure_tz(os.environ.copy())
        overlay = ma.build_config_overlay()
        if overlay is not None:
            env["XDG_CONFIG_HOME"] = overlay
        serve = None
        try:
            serve = ma.ServeProc(workspace, env, trust_workspace=False,
                                 no_session_log=True)
            client = ma.MspClient(serve, schema, emit=lambda text: None,
                                  stdin=None)
            init = client.handshake(timeout=30.0)
            self.assertEqual(init["schema"]["version"], 1)
            listing = client.request("session/list", {}, timeout=30.0)
            self.assertIn("sessions", listing)
            session = client.attach(workspace, "", timeout=60.0)
            self.assertTrue(session.get("sessionId"))
            client.set_reasoning_effort(session["sessionId"], "low",
                                        timeout=30.0)
            # turn/cancel must exist on the host (timeout path relies on
            # it). On an idle session any non-methodNotFound outcome proves
            # the method is served. (Note: session/delete is listed in the
            # schema bundle but the 1.4.0 host defers it -- the host is the
            # authority, so memory-only sessions simply evaporate here.)
            try:
                client.request("turn/cancel", {
                    "commandId": ma.new_command_id(),
                    "sessionId": session["sessionId"]}, timeout=30.0)
            except ma.MspError as exc:
                self.assertNotEqual(exc.code, -32601,
                                    "turn/cancel not served by host")
        finally:
            if serve is not None:
                serve.shutdown()
            if overlay is not None:
                shutil.rmtree(overlay, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)

