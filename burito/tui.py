"""Native terminal adapter for the shared Burito web/Eve runtime."""

import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen
import uuid

from rich.markdown import Markdown as RichMarkdown
from textual import work
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Button, Footer, Input, Static, TextArea
from .identity import CREATOR_NAME


ROOT = Path(__file__).resolve().parent.parent
TEST_PHRASE = f"Hello. I am Burito, created by {CREATOR_NAME}. Your speaker test has started."
COMMANDS = ("/help", "/new", "/sessions", "/resume", "/status", "/model", "/voice",
            "/mic", "/speaker", "/memory", "/projects", "/clear", "/settings", "/exit")


def speech_chunks(text, max_bytes=2200):
    chunks, current = [], ""
    sentences = re.findall(r"[^.!?]+(?:[.!?]+|$)", text)
    for sentence in sentences:
        for word in sentence.split():
            if len(word.encode("utf-8")) > max_bytes:
                raise ValueError("A single response token exceeds the local speech limit.")
            candidate = f"{current} {word}".strip()
            if current and len(candidate.encode("utf-8")) > max_bytes:
                chunks.append(current)
                current = word
            else:
                current = candidate
    if current:
        chunks.append(current)
    return chunks


class Backend:
    def __init__(self, base_url):
        parsed = urlsplit(base_url)
        if parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost", "::1"}:
            raise ValueError("The terminal client only connects to a local HTTP Burito runtime.")
        self.base_url = base_url.rstrip("/")

    def request(self, path, method="GET", data=None, timeout=20):
        body = json.dumps(data).encode() if data is not None else None
        request = Request(self.base_url + path, body, {"Content-Type": "application/json"}, method=method)
        try:
            with urlopen(request, timeout=timeout) as response:
                payload = response.read(8_000_001)
                if len(payload) > 8_000_000:
                    raise ValueError("Burito runtime response exceeded the 8 MB limit.")
                if "application/json" in response.headers.get("Content-Type", ""):
                    return json.loads(payload)
                return payload
        except HTTPError as error:
            try:
                details = json.loads(error.read(64_001))
            except (ValueError, OSError):
                details = {}
            finally:
                error.close()
            raise RuntimeHTTPError(error.code, details.get("error", f"Burito runtime returned HTTP {error.code}.")) from error
        except ValueError as error:
            raise RuntimeError("Burito runtime returned invalid JSON.") from error
        except (URLError, TimeoutError, OSError) as error:
            raise RuntimeError(f"Burito runtime is unavailable: {error}") from error

    def stream(self, conversation, request_id, message, on_event, retry=None):
        data = {"conversation": conversation, "requestId": request_id, "message": message}
        if retry:
            data["retry"] = retry
        body = json.dumps(data).encode()
        request = Request(self.base_url + "/api/turns", body,
                          {"Content-Type": "application/json", "Accept": "application/x-ndjson"},
                          method="POST")
        try:
            with urlopen(request, timeout=150) as response:
                if "ndjson" not in response.headers.get("Content-Type", ""):
                    result = json.loads(response.read(64_001))
                    if result.get("identityResponse"):
                        on_event({"type": "done", "status": "completed", "reply": result["reply"]})
                        return
                    raise RuntimeError(result.get("error", "Burito did not start this turn."))
                for line in response:
                    if len(line) > 64_000:
                        raise RuntimeError("Burito returned an oversized stream event.")
                    if line.strip():
                        on_event(json.loads(line))
        except HTTPError as error:
            error.close()
            raise RuntimeHTTPError(error.code, f"Burito runtime returned HTTP {error.code}.") from error
        except ValueError as error:
            raise RuntimeError("Burito runtime returned an invalid stream event.") from error
        except (URLError, TimeoutError, OSError) as error:
            raise RuntimeError(f"Burito runtime disconnected: {error}") from error


class RuntimeHTTPError(RuntimeError):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


class Composer(TextArea):
    """Send on Enter; terminals that cannot encode Shift+Enter use Ctrl+J for newline."""

    async def _on_key(self, event):
        if event.key in {"enter", "ctrl+enter", "shift+enter"}:
            event.stop()
            event.prevent_default()
            if event.key == "shift+enter":
                self.insert("\n")
            else:
                self.app.action_send()
            return
        if event.key == "ctrl+j":
            event.stop()
            event.prevent_default()
            self.insert("\n")
            return
        await super()._on_key(event)


class CommandPalette(ModalScreen[str | None]):
    BINDINGS = [("escape", "dismiss(None)", "Close")]
    CSS = """
    CommandPalette { align: center middle; }
    #palette { width: 72; height: auto; max-height: 18; border: round #52d6ad; background: #10171d; padding: 1 2; }
    #palette-hint { color: #aab8c2; margin: 1 0; }
    """

    def compose(self) -> ComposeResult:
        with VerticalScroll(id="palette"):
            yield Static("BURITO COMMAND PALETTE", classes="title")
            yield Input(placeholder="Type a command, e.g. /status", id="palette-input")
            yield Static("  ".join(COMMANDS), id="palette-hint")

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.dismiss(event.value.strip())


class RenameSession(ModalScreen[str | None]):
    BINDINGS = [("escape", "dismiss(None)", "Cancel")]
    CSS = """
    RenameSession { align: center middle; }
    #rename-dialog { width: 68; height: auto; padding: 1 2; border: round #55d8b1; background: #111820; }
    """

    def __init__(self, title):
        super().__init__()
        self.title_value = title

    def compose(self) -> ComposeResult:
        with Vertical(id="rename-dialog"):
            yield Static("RENAME CONVERSATION", classes="eyebrow")
            yield Input(value=self.title_value, placeholder="Conversation name", id="rename-input")
            yield Static("Enter saves · Esc cancels", classes="muted")

    def on_mount(self):
        self.query_one("#rename-input", Input).focus()

    def on_input_submitted(self, event: Input.Submitted):
        self.dismiss(event.value.strip() or None)


class SettingsPanel(ModalScreen[str | None]):
    BINDINGS = [("escape", "dismiss(None)", "Close")]
    CSS = """
    SettingsPanel { align: center middle; }
    #settings-dialog { width: 72; height: auto; padding: 1 2; border: round #55d8b1; background: #111820; }
    #settings-dialog Button { width: 1fr; margin: 1 0 0 0; }
    """

    def __init__(self, enabled, volume, language):
        super().__init__()
        self.enabled, self.volume, self.language = enabled, volume, language

    def compose(self) -> ComposeResult:
        with Vertical(id="settings-dialog"):
            yield Static("BURITO SETTINGS", classes="eyebrow")
            yield Static(f"Voice responses: {'on' if self.enabled else 'off'} · volume {self.volume:.2f} · Whisper {self.language}", id="settings-summary")
            yield Button("Toggle spoken responses", id="settings-voice")
            yield Button("Test speaker", id="settings-speaker")
            yield Button("Close", id="settings-close")

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "settings-close":
            self.dismiss(None)
        else:
            self.dismiss(event.button.id)


class BuritoTUI(App):
    TITLE = "BURITO"
    SUB_TITLE = "Local-first cognitive companion"
    CSS = """
    Screen { background: #0b1015; color: #e2e8ee; }
    Header { background: #0d141a; color: #d7e0e7; }
    #shell { height: 1fr; }
    #sidebar { width: 28; min-width: 22; padding: 1; background: #10171d; border-right: solid #24313a; }
    #sidebar-brand { height: 2; color: #61e6bc; text-style: bold; }
    #creator { height: 2; color: #93a2ad; }
    #nav { height: auto; margin: 1 0; }
    #nav Button { width: 1fr; min-height: 1; height: 3; margin: 0 0 1 0; border: none; background: #151f26; color: #d3dde4; content-align: left middle; }
    #nav Button:hover, #sessions Button:hover { background: #1d2b32; }
    #session-search { margin: 1 0 0 0; border: round #283740; background: #0e151a; }
    #sessions-label, .eyebrow { height: 1; color: #7f909b; text-style: bold; }
    #sessions { height: 1fr; min-height: 3; scrollbar-size: 1 1; }
    #sessions Button { width: 1fr; height: 3; min-height: 1; margin: 0 0 1 0; padding: 0 1; border: none; background: transparent; color: #b7c3ca; content-align: left middle; }
    #sidebar-bottom { height: auto; }
    #sidebar-bottom Button { width: 1fr; min-height: 1; height: 3; margin: 0 0 1 0; border: none; background: #151f26; color: #c0ccd3; content-align: left middle; }
    #workspace { width: 1fr; height: 1fr; }
    #toolbar { height: 3; padding: 0 1; background: #0e151a; border-bottom: solid #202d35; }
    #sidebar-toggle { width: 7; min-width: 5; height: 3; border: none; background: transparent; color: #61e6bc; }
    #session-title { width: 1fr; padding: 1 1; color: #dce5ea; text-style: bold; }
    #runtime-badge { width: auto; padding: 1 1; color: #61e6bc; }
    #messages { height: 1fr; padding: 1 3; scrollbar-color: #42635e; }
    .message-row { height: auto; margin: 0 0 1 0; padding: 0 1; }
    .message-row.compact { height: 3; overflow: hidden; }
    .message-row.compact .message-body { height: 1; overflow: hidden; }
    .message-row.compact .message-actions { display: none; }
    .message-label { height: 1; color: #8899a4; text-style: bold; }
    .message-body { height: auto; padding: 0 1; color: #e2e8ee; border-left: tall #34504c; }
    .user .message-body { border-left: tall #55d8b1; }
    .assistant .message-body { border-left: tall #6686a0; }
    .message-actions { height: 3; padding-left: 2; }
    .message-actions Button { min-width: 8; height: 3; margin-right: 1; border: none; background: transparent; color: #90a1ad; }
    #progress { height: 1; padding: 0 2; color: #55d8b1; }
    #composer-wrap { height: auto; max-height: 13; padding: 0 2 1 2; background: #0d1419; border-top: solid #25343c; }
    #composer-meta { height: 1; padding: 0 1; color: #8a9aa4; }
    #composer { height: 4; min-height: 3; max-height: 8; padding: 0 1; border: round #35474f; background: #111a20; }
    #composer:focus { border: round #55d8b1; }
    #composer-actions { height: 3; align: right middle; }
    #composer-actions Button { min-width: 11; height: 3; margin-left: 1; border: none; background: #18242b; color: #d5e0e5; }
    #send-message { background: #55d8b1; color: #0a1714; text-style: bold; }
    #status { height: 1; padding: 0 2; color: #aab8c2; background: #111a20; }
    #diagnostics { display: none; width: 30; padding: 1; background: #10171d; border-left: solid #24313a; }
    #diagnostics.open { display: block; }
    .muted { color: #82919a; }
    .title { color: #61e6bc; text-style: bold; }
    """
    BINDINGS = [
        ("enter", "send", "Send"), ("ctrl+enter", "send", "Send"),
        ("ctrl+b", "toggle_sidebar", "Sidebar"),
        ("f2", "toggle_diagnostics", "Diagnostics"), ("ctrl+r", "toggle_recording", "Record/stop"),
        ("escape", "cancel_operation", "Cancel/stop"), ("ctrl+p", "command_palette", "Commands"),
        ("ctrl+q", "quit", "Exit"),
    ]

    def __init__(self, base_url, model, context_tokens, *, allow_personal_records=False):
        super().__init__()
        self.base_url, self.model, self.context_tokens = base_url, model, context_tokens
        self.backend = Backend(base_url)
        # Tests, screenshots and previews are data-isolated unless the normal
        # user-launched TUI explicitly opts into this boundary.
        self.allow_personal_records = allow_personal_records
        self.conversation = None
        self.speech_enabled = False
        self.mic_target = ""
        self.speaker_target = ""
        self.speech_language = "en"
        self.speech_volume = 0.8
        self.speech_cancel = None
        self.request_id = None
        self.turn_busy = False
        self.record_process = None
        self.record_dir = None
        self.record_timer = None
        self.play_process = None
        self.server_process = None
        self.start_runtime = True
        self.last_reply = ""
        self.last_user_message = ""
        self.last_turn_id = None
        self.runtime_status = {}
        self._session_search_timer = None
        self._session_search = ""
        self._collapsed_messages = False
        self.sidebar_visible = True
        self.diagnostics_visible = False
        self.settings_path = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "burito" / "terminal.json"

    def compose(self) -> ComposeResult:
        with Horizontal(id="shell"):
            with Vertical(id="sidebar"):
                yield Static("◈ BURITO", id="sidebar-brand")
                yield Static("Loading verified project identity…", id="creator")
                with Vertical(id="nav"):
                    yield Button("＋  New conversation", id="nav-new")
                    yield Input(placeholder="Search sessions", id="session-search")
                    yield Static("RECENT", id="sessions-label")
                    yield VerticalScroll(id="sessions")
                with Vertical(id="sidebar-bottom"):
                    yield Button("▤  Projects", id="nav-projects")
                    yield Button("◉  Memory", id="nav-memory")
                    yield Button("◈  Model & runtime", id="nav-model")
                    yield Button("♫  Voice settings", id="nav-voice")
                    yield Button("✎  Rename session", id="nav-rename")
                    yield Button("⚙  Settings", id="nav-settings")
                    yield Button("⊙  Diagnostics", id="nav-diagnostics")
            with Vertical(id="workspace"):
                with Horizontal(id="toolbar"):
                    yield Button("☰", id="sidebar-toggle")
                    yield Static("Conversation", id="session-title")
                    yield Button("Compact", id="density-toggle")
                    yield Static("Connecting…", id="runtime-badge")
                yield VerticalScroll(id="messages")
                yield Static("", id="progress")
                with Vertical(id="composer-wrap"):
                    yield Static("Model connecting · voice off", id="composer-meta")
                    yield Composer(placeholder="Message Burito…", id="composer")
                    with Horizontal(id="composer-actions"):
                        yield Button("◉  Record", id="record-toggle")
                        yield Button("♫  Voice off", id="voice-toggle")
                        yield Button("Retry", id="retry-turn")
                        yield Button("■  Stop", id="stop-operation")
                        yield Button("Send  ↵", id="send-message", variant="primary")
                    yield Static("Ready · Enter sends · Shift+Enter/Ctrl+J newline", id="status")
            with Vertical(id="diagnostics"):
                yield Static("LIVE STATUS", classes="eyebrow")
                yield Static("Eve · checking", id="diag-runtime")
                yield Static("Model · checking", id="diag-model")
                yield Static("Microphone · checking", id="diag-mic")
                yield Static("Speaker · checking", id="diag-speaker")
                yield Static("Memory · checking", id="diag-memory")
                yield Static("Identity · checking", id="diag-identity")
        yield Footer()

    def on_mount(self) -> None:
        self._load_settings()
        self._sync_voice_toggle()
        self.query_one("#retry-turn", Button).display = False
        if self.start_runtime:
            self._connect_backend()
        self.query_one("#composer", Composer).focus()
        self._apply_layout(self.size.width)
        self.set_interval(10, self._refresh_status)

    def on_resize(self, event):
        self._apply_layout(event.size.width)

    def _apply_layout(self, width):
        self.query_one("#sidebar").display = self.sidebar_visible and width >= 70
        self.query_one("#diagnostics").display = self.diagnostics_visible and width >= 96

    def _load_settings(self):
        try:
            settings = json.loads(self.settings_path.read_text())
            self.speech_enabled = settings.get("speak_responses") is True
            self.mic_target = settings.get("mic_target", "")
            self.speaker_target = settings.get("speaker_target", "")
            self.speech_language = settings.get("speech_language", "en")
            if self.speech_language not in {"en", "ne", "hi", "auto"}:
                self.speech_language = "en"
            self.speech_volume = max(0.0, min(1.0, float(settings.get("speech_volume", 0.8))))
        except (OSError, ValueError, TypeError, AttributeError):
            self.speech_enabled = False

    def _save_settings(self):
        if self.settings_path.parent.is_symlink() or self.settings_path.is_symlink():
            raise OSError("Burito terminal settings path must not be a symlink.")
        self.settings_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        os.chmod(self.settings_path.parent, 0o700)
        fd, temporary = tempfile.mkstemp(prefix=".settings-", dir=self.settings_path.parent)
        try:
            os.fchmod(fd, 0o600)
            with os.fdopen(fd, "w") as stream:
                json.dump({"speak_responses": self.speech_enabled,
                           "mic_target": self.mic_target, "speaker_target": self.speaker_target,
                           "speech_volume": self.speech_volume, "speech_language": self.speech_language}, stream)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.settings_path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

    def _persist_settings(self):
        try:
            self._save_settings()
        except OSError as error:
            self._set_status(f"Could not save terminal preferences: {error}")
            return False
        return True

    def _connect_backend(self):
        try:
            status = self.backend.request("/api/status", timeout=4)
            self._apply_runtime_status(status)
            if self.allow_personal_records and status.get("status") == "ready":
                self._resume_latest_conversation()
        except RuntimeHTTPError as error:
            self._set_status(f"An existing Burito runtime is responding with HTTP {error.status}: {error}")
        except RuntimeError:
            self._start_backend()

    @work(thread=True, exclusive=True)
    def _start_backend(self):
        log_dir = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local/state")) / "burito"
        try:
            log_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
            if log_dir.is_symlink():
                raise OSError("Burito runtime log directory must not be a symlink.")
            os.chmod(log_dir, 0o700)
            log_path = log_dir / "tui-runtime.log"
            fd = os.open(log_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0), 0o600)
            log = os.fdopen(fd, "ab", buffering=0)
        except OSError as error:
            self.call_from_thread(self._set_status, f"Cannot prepare the private runtime log: {error}")
            return
        try:
            self.server_process = subprocess.Popen(
                [sys.executable, "-m", "burito", "web", "--model", self.model,
                 "--context-tokens", str(self.context_tokens), "--port", str(urlsplit(self.base_url).port or 8765),
                 "--include-project", "--include-experiences", "--include-academy"],
                cwd=ROOT, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                start_new_session=True,
            )
        except OSError as error:
            log.close()
            self.call_from_thread(self._set_status, f"Runtime launch failed: {error}")
            return
        log.close()
        for _ in range(60):
            if self.server_process.poll() is not None:
                self.call_from_thread(self._set_status, f"Runtime exited; see {log_path}")
                return
            try:
                status = self.backend.request("/api/status", timeout=2)
                self.call_from_thread(self._apply_runtime_status, status)
                if self.allow_personal_records:
                    self.call_from_thread(self._resume_latest_conversation)
                return
            except RuntimeError:
                time.sleep(1)
        self.call_from_thread(self._set_status, f"Runtime did not become ready; see {log_path}")

    def _set_status(self, text):
        self.query_one("#status", Static).update(text)
        self.query_one("#progress", Static).update(text if any(word in text.lower() for word in
            ("thinking", "generating", "listening", "transcrib", "speech", "error", "failed", "cancel")) else "")

    def _apply_runtime_status(self, value):
        self.runtime_status = value
        model = value.get("model", "unknown")
        state = "READY" if value.get("status") == "ready" else "UNAVAILABLE"
        speech = "on" if self.speech_enabled else "off"
        microphone = "ready" if value.get("transcriptionAvailable") else "unavailable"
        speaker = "ready" if value.get("synthesisAvailable") else "unavailable"
        identity = "identity verified" if value.get("identityIntegrity", {}).get("ok") else "identity warning"
        creator = value.get("identity", {}).get("core_identity", {}).get("original_creator")
        if creator and value.get("identityIntegrity", {}).get("ok"):
            self.query_one("#creator", Static).update(f"Created by {creator} · verified canonical project identity")
        self._update_status_widgets(state, model, microphone, speaker, identity, value.get("brainStatus"))
        # Status refreshes are also used by previews and diagnostics. Keep
        # them metadata-only; personal records need an explicit runtime opt-in.

    def _resume_latest_conversation(self):
        if not self.allow_personal_records:
            return
        self._load_sessions()
        sessions = self.backend.request("/api/conversations")
        if sessions.get("conversations"):
            self.conversation = sessions["conversations"][0]["id"]
            self.call_later(self._load_conversation, self.conversation)
        else:
            self._new_conversation()

    def _refresh_status(self):
        self._refresh_status_worker()

    @work(thread=True, exclusive=True)
    def _refresh_status_worker(self):
        try:
            value = self.backend.request("/api/status", timeout=4)
            self.call_from_thread(self._apply_status_widgets, value)
        except RuntimeError as error:
            self.call_from_thread(self._set_status, str(error))

    def _apply_status_widgets(self, value):
        self.runtime_status = value
        identity = value.get("identity", {}).get("core_identity", {}).get("original_creator")
        verified = value.get("identityIntegrity", {}).get("ok") is True
        if identity and verified:
            self._update_creator(identity)
        self._update_status_widgets(
            "READY" if value.get("status") == "ready" else "UNAVAILABLE",
            value.get("model", "unknown"),
            "ready" if value.get("transcriptionAvailable") else "unavailable",
            "ready" if value.get("synthesisAvailable") else "unavailable",
            "identity verified" if verified else "identity warning",
            value.get("brainStatus"),
        )

    def _update_status_widgets(self, state, model, microphone, speaker, identity, brain):
        storage_mode = self.runtime_status.get("storageMode")
        brain_label = brain if brain is not None else "runtime API behind checkout; restart needed"
        runtime_state = "RESTART NEEDED" if brain is None else state
        self._set_status(f"{runtime_state} · {model} · {storage_mode or 'storage unknown'} {brain_label} · mic {microphone} · speaker {speaker} · voice {'on' if self.speech_enabled else 'off'} · {identity}")
        self.query_one("#runtime-badge", Static).update(f"● {runtime_state} · {model}")
        self.query_one("#composer-meta", Static).update(
            f"{model} · microphone {microphone} · speaker {speaker} · voice {'on' if self.speech_enabled else 'off'}")
        version = self.runtime_status.get("runtimeVersion", "unknown")
        build_id = self.runtime_status.get("sourceBuildId", "unreported")
        self.query_one("#diag-runtime", Static).update(f"Eve · {state.lower()} · Burito {version} · build {build_id}")
        self.query_one("#diag-model", Static).update(f"Model · {model} · {self.context_tokens:,} configured tokens")
        self.query_one("#diag-mic", Static).update(f"Microphone · {microphone}")
        self.query_one("#diag-speaker", Static).update(f"Speaker · {speaker}")
        self.query_one("#diag-memory", Static).update(f"Memory · {storage_mode or 'unknown'} · {brain_label}")
        self.query_one("#diag-identity", Static).update(f"Identity · {identity}")
        self._sync_voice_toggle()

    def _status_text(self, value):
        model = value.get("model", "unknown")
        state = "READY" if value.get("status") == "ready" else "UNAVAILABLE"
        identity = "identity verified" if value.get("identityIntegrity", {}).get("ok") else "identity warning"
        return f"{state} · {model} · {value.get('storageMode', 'storage unknown')} {value.get('brainStatus', 'not reported by runtime')} · mic {'ready' if value.get('transcriptionAvailable') else 'unavailable'} · speaker {'ready' if value.get('synthesisAvailable') else 'unavailable'} · voice {'on' if self.speech_enabled else 'off'} · {identity}"

    def _update_creator(self, creator):
        self.query_one("#creator", Static).update(f"Created by {creator} · verified canonical project identity")

    def action_toggle_sidebar(self):
        self.sidebar_visible = not self.sidebar_visible
        self._apply_layout(self.size.width)

    def action_toggle_density(self):
        self._collapsed_messages = not self._collapsed_messages
        self.query_one("#density-toggle", Button).label = "Expanded" if self._collapsed_messages else "Compact"
        for message in self.query(".message-row"):
            if self._collapsed_messages:
                message.add_class("compact")
            else:
                message.remove_class("compact")

    def action_toggle_diagnostics(self):
        self.diagnostics_visible = not self.diagnostics_visible
        self._apply_layout(self.size.width)

    def on_button_pressed(self, event: Button.Pressed):
        button = event.button
        actions = {
            "nav-new": self._new_conversation,
            "send-message": self.action_send,
            "density-toggle": self.action_toggle_density,
            "record-toggle": self.action_toggle_recording,
            "voice-toggle": self._toggle_voice,
            "stop-operation": self.action_cancel_operation,
            "sidebar-toggle": self.action_toggle_sidebar,
            "nav-projects": self._projects_worker,
            "nav-memory": self._memory_worker,
            "nav-model": self._refresh_status_worker,
            "nav-diagnostics": self.action_toggle_diagnostics,
            "nav-rename": self._rename_session,
        }
        if button.id in actions:
            actions[button.id]()
        elif button.id in {"nav-voice", "nav-settings"}:
            self.push_screen(SettingsPanel(self.speech_enabled, self.speech_volume, self.speech_language),
                             self._settings_result)
        elif button.id == "retry-turn":
            self._retry_last_turn()
        elif button.has_class("session-item"):
            if self.turn_busy:
                self._set_status("Cancel the active response before switching conversations.")
            else:
                self._resume_worker(button.name)
        elif button.has_class("reply-play"):
            self._start_speech(button.tooltip or "")
        elif button.has_class("reply-stop"):
            self._cancel_speech()
            self._set_status("Speech cancelled")
        elif button.has_class("reply-copy"):
            self._copy_text(button.tooltip or "")

    def _settings_result(self, result):
        if result == "settings-voice":
            self.speech_enabled = not self.speech_enabled
            if not self.speech_enabled:
                self._cancel_speech()
            self._sync_voice_toggle()
            self._persist_settings()
            self._refresh_status_worker()
        elif result == "settings-speaker":
            self._start_speech(TEST_PHRASE)

    def _rename_session(self):
        if not self.allow_personal_records:
            self._set_status("Personal conversation access is disabled in this isolated preview.")
            return
        if self.conversation:
            self.push_screen(RenameSession(self.query_one("#session-title", Static).renderable),
                             self._rename_result)

    def _rename_result(self, title):
        if title and self.conversation:
            self._rename_worker(self.conversation, title)

    @work(thread=True, exclusive=True)
    def _rename_worker(self, conversation, title):
        if not self.allow_personal_records:
            return
        try:
            result = self.backend.request(f"/api/conversations/{conversation}", "PATCH", {"title": title})
            self.call_from_thread(self._set_session_title, result.get("title", title))
            self.call_from_thread(self._load_sessions)
        except RuntimeError as error:
            self.call_from_thread(self._set_status, str(error))

    def _set_session_title(self, title):
        self.query_one("#session-title", Static).update(title)

    def _sync_voice_toggle(self):
        self.query_one("#voice-toggle", Button).label = f"♫  Voice {'on' if self.speech_enabled else 'off'}"
        microphone = "ready" if self.runtime_status.get("transcriptionAvailable") else "unavailable"
        speaker = "ready" if self.runtime_status.get("synthesisAvailable") else "unavailable"
        self.query_one("#composer-meta", Static).update(
            f"{self.runtime_status.get('model', self.model)} · microphone {microphone} · speaker {speaker} · voice {'on' if self.speech_enabled else 'off'}")

    def _toggle_voice(self):
        self.speech_enabled = not self.speech_enabled
        if not self.speech_enabled:
            self._cancel_speech()
        self._sync_voice_toggle()
        if self._persist_settings():
            self._set_status(f"Voice responses {'enabled' if self.speech_enabled else 'disabled'}")

    def _retry_last_turn(self):
        if not self.allow_personal_records:
            self._set_status("Personal conversation access is disabled in this isolated preview.")
            return
        if not self.conversation or not self.last_turn_id or self.turn_busy:
            return
        self.request_id = uuid.uuid4().hex
        self.turn_busy = True
        self.query_one("#retry-turn", Button).display = False
        self._set_status("Retrying the last failed turn")
        self._send_worker(self.conversation, self.request_id, self.last_user_message,
                          self.last_turn_id)

    def _copy_text(self, text):
        utility = shutil.which("wl-copy") or shutil.which("xclip")
        if not utility:
            self._set_status("Clipboard utility unavailable; select and copy the response in the terminal.")
            return
        command = [utility] if utility.endswith("wl-copy") else [utility, "-selection", "clipboard"]
        try:
            subprocess.run(command, input=text, text=True, timeout=3, check=True)
            self._set_status("Response copied to the local clipboard.")
        except (OSError, subprocess.SubprocessError) as error:
            self._set_status(f"Clipboard copy failed: {error}")

    def on_input_changed(self, event: Input.Changed):
        if event.input.id == "session-search":
            self._session_search = event.value
            if self._session_search_timer:
                self._session_search_timer.stop()
            self._session_search_timer = self.set_timer(0.3, self._load_sessions)

    def on_text_area_changed(self, event: Composer.Changed):
        if event.text_area.id == "composer":
            event.text_area.styles.height = min(8, max(4, event.text_area.text.count("\n") + 3))
            self.query_one("#composer-meta", Static).update(
                f"{self.model} · microphone {'recording' if self.record_process else ('ready' if self.runtime_status.get('transcriptionAvailable') else 'unavailable')} · "
                f"speaker {'ready' if self.runtime_status.get('synthesisAvailable') else 'unavailable'} · voice {'on' if self.speech_enabled else 'off'}")

    def _load_sessions(self):
        if not self.allow_personal_records:
            self._set_status("Personal conversations are disabled in this isolated preview.")
            return
        self._sessions_worker(self._session_search)

    def _render_sessions(self, sessions):
        panel = self.query_one("#sessions", VerticalScroll)
        panel.remove_children()
        if not sessions:
            panel.mount(Static("No conversations found.", classes="muted"))
        for session in sessions:
            panel.mount(Button(session.get("title", "Conversation"), name=session["id"],
                               classes="session-item", tooltip=session.get("updated", "")))

    def _new_conversation(self):
        if not self.allow_personal_records:
            self._set_status("Personal conversation access is disabled in this isolated preview.")
            return
        if self.turn_busy:
            self._set_status("Cancel the active response before starting another conversation.")
            return
        self.conversation = self.backend.request("/api/conversations", method="POST")["id"]
        self.query_one("#messages", VerticalScroll).remove_children()
        self.stream_widget = self.stream_row = self.stream_actions = self.stream_play_button = self.stream_copy_button = None
        self.query_one("#session-title", Static).update("New conversation")
        self.last_turn_id = None
        self.last_user_message = ""
        self._load_sessions()
        self._set_status("New conversation · shared local runtime")

    @work(thread=True, exclusive=True)
    def _load_conversation(self, conversation):
        if not self.allow_personal_records:
            return
        try:
            result = self.backend.request(f"/api/conversations/{conversation}")
            self.call_from_thread(self._display_history, result)
        except RuntimeError as error:
            self.call_from_thread(self._set_status, str(error))

    def _display_history(self, result):
        messages = self.query_one("#messages", VerticalScroll)
        messages.remove_children()
        self.stream_widget = self.stream_row = self.stream_actions = self.stream_play_button = self.stream_copy_button = None
        for turn in result.get("turns", []):
            self._add_message("YOU", turn.get("message", ""), "user")
            if turn.get("reply"):
                self._add_message("BURITO", turn["reply"], "assistant")
            if turn.get("status") in {"failed", "cancelled", "interrupted"}:
                self.last_turn_id = turn.get("id")
                self.last_user_message = turn.get("message", "")
        self.query_one("#session-title", Static).update(result.get("title", "Conversation"))
        messages.scroll_end(animate=False)

    def _add_message(self, label, content, role):
        messages = self.query_one("#messages", VerticalScroll)
        follow = messages.scroll_y >= messages.max_scroll_y - 1
        children = [Static(label, classes="message-label"),
                    Static(RichMarkdown(content, code_theme="monokai"), classes="message-body")]
        if role == "assistant" and content:
            actions, _, _ = self._reply_actions(content)
            children.append(actions)
        row = Vertical(*children, classes=f"message-row {role}{' compact' if self._collapsed_messages else ''}")
        messages.mount(row)
        if follow:
            messages.scroll_end(animate=False)

    def action_send(self):
        editor = self.query_one("#composer", Composer)
        text = editor.text.strip()
        if not text:
            return
        if text.startswith("/"):
            editor.clear()
            self._command(text)
            return
        if not self.conversation:
            self._set_status("Runtime is not ready; message was not sent.")
            return
        if self.turn_busy:
            self._set_status("A response is already active. Press Escape to cancel it first.")
            return
        self._cancel_speech()
        editor.clear()
        self._add_message("YOU", text, "user")
        self.last_user_message = text
        self.last_turn_id = None
        self.request_id = uuid.uuid4().hex
        self.turn_busy = True
        self._set_status("Thinking · sending through shared Eve/Ollama runtime")
        self._send_worker(self.conversation, self.request_id, text)

    @work(thread=True, exclusive=True)
    def _send_worker(self, conversation, request_id, text, retry=None):
        if not self.allow_personal_records:
            self.call_from_thread(self._set_status, "Personal conversation access is disabled in this isolated preview.")
            return
        reply = []
        try:
            def event_received(event):
                if event.get("type") == "start":
                    self.call_from_thread(self._remember_turn, event.get("turnId"), request_id)
                elif event.get("type") == "delta":
                    reply.append(event.get("text", ""))
                    self.call_from_thread(self._update_stream, "".join(reply), request_id)
                elif event.get("type") == "done":
                    final = event.get("reply", "")
                    if event.get("status") == "completed" and final.strip():
                        reply[:] = [final]
                    self.call_from_thread(self._complete_turn,
                                          {**event, "reply": final or "".join(reply)}, request_id)
            self.backend.stream(conversation, request_id, text, event_received, retry)
        except RuntimeError as error:
            self.call_from_thread(self._turn_failed, str(error), request_id)

    def _remember_turn(self, turn_id, request_id=None):
        if request_id is not None and request_id != self.request_id:
            return
        if turn_id:
            self.last_turn_id = turn_id

    def _turn_failed(self, error, request_id=None):
        if request_id is not None and request_id != self.request_id:
            return
        self.request_id = None
        self.turn_busy = False
        self.stream_widget = None
        self.stream_row = None
        self.stream_actions = None
        self.stream_play_button = self.stream_copy_button = None
        self._set_status(error)
        self.query_one("#retry-turn", Button).display = bool(self.last_turn_id)

    def _reply_actions(self, content, *, visible=True):
        play = Button("Play", classes="reply-play", tooltip=content)
        copy = Button("Copy", classes="reply-copy", tooltip=content)
        actions = Horizontal(
            play,
            Button("Stop", classes="reply-stop"),
            copy,
            classes="message-actions",
        )
        actions.display = visible
        return actions, play, copy

    def _update_stream(self, text, request_id=None):
        if request_id is not None and request_id != self.request_id:
            return
        messages = self.query_one("#messages", VerticalScroll)
        if not hasattr(self, "stream_widget") or self.stream_widget is None:
            follow = messages.scroll_y >= messages.max_scroll_y - 1
            self.stream_widget = Static(RichMarkdown("Thinking…", code_theme="monokai"), classes="message-body")
            self.stream_actions, self.stream_play_button, self.stream_copy_button = self._reply_actions(
                "", visible=False)
            row = Vertical(Static("BURITO", classes="message-label"), self.stream_widget,
                           self.stream_actions,
                           classes="message-row assistant")
            messages.mount(row)
            self.stream_row = row
            self._follow_stream = follow
        self.stream_widget.update(RichMarkdown(text or "Thinking…", code_theme="monokai"))
        if self._follow_stream:
            messages.scroll_end(animate=False)

    def _complete_turn(self, event, request_id=None):
        if request_id is not None and request_id != self.request_id:
            return
        status = event.get("status")
        self._set_status("Response complete" if status == "completed" else f"Response {status or 'ended'}")
        reply = event.get("reply", "")
        if reply and status == "completed":
            if not hasattr(self, "stream_widget") or self.stream_widget is None:
                self._add_message("BURITO", reply, "assistant")
            else:
                self.stream_widget.update(RichMarkdown(reply, code_theme="monokai"))
                self.stream_play_button.tooltip = reply
                self.stream_copy_button.tooltip = reply
                self.stream_actions.display = True
        elif reply and getattr(self, "stream_widget", None) is not None:
            self.stream_widget.update(RichMarkdown(reply, code_theme="monokai"))
        self.stream_widget = None
        self.stream_row = None
        self.stream_actions = None
        self.stream_play_button = self.stream_copy_button = None
        self.request_id = None
        self.turn_busy = False
        if status == "completed" and reply:
            self.last_reply = reply
            self.last_turn_id = None
            if self.speech_enabled:
                self._start_speech(reply)
            else:
                self._set_status("Response complete · voice responses are off")
        elif status in {"failed", "cancelled", "interrupted"}:
            self.last_turn_id = event.get("turnId") or self.last_turn_id
            self._set_status(f"Response {status} · press Retry to try again")
            self.query_one("#retry-turn", Button).display = bool(self.last_user_message)

    def _command(self, text):
        command, _, argument = text.partition(" ")
        if command == "/help":
            self._add_message("BURITO", "Commands: " + ", ".join(COMMANDS) + "\n\nEnter sends · Shift+Enter adds a line; use Ctrl+J when your terminal cannot distinguish Shift+Enter. Ctrl+Enter also sends.", "assistant")
        elif command == "/new":
            self._new_conversation()
        elif command == "/sessions":
            self._sessions_worker(argument.strip())
        elif command == "/resume" and argument:
            if re.fullmatch(r"[a-f0-9]{32}", argument.strip()):
                self._resume_worker(argument.strip())
            else:
                self._set_status("Use /resume with a conversation ID shown by /sessions.")
        elif command in ("/status", "/model"):
            self._refresh_status_worker()
        elif command == "/voice":
            parts = argument.strip().split()
            if parts and parts[0].lower() == "volume" and len(parts) == 2:
                try:
                    self.speech_volume = max(0.0, min(1.0, float(parts[1])))
                except ValueError:
                    self._set_status("Use /voice volume 0.0-1.0")
                    return
            else:
                self.speech_enabled = parts[0].lower() in {"on", "enabled", "true"} if parts else not self.speech_enabled
            if not self.speech_enabled:
                self._cancel_speech()
            if not self._persist_settings():
                return
            self._sync_voice_toggle()
            self._refresh_status_worker()
        elif command == "/speaker":
            if argument.strip() == "test":
                self._start_speech(TEST_PHRASE)
            elif argument.strip():
                self.speaker_target = argument.strip()[:120]
                if self._persist_settings():
                    self._set_status(f"PipeWire speaker target set to {self.speaker_target}")
            else:
                self._device_list("output")
        elif command == "/mic":
            parts = argument.strip().split(maxsplit=1)
            if len(parts) == 2 and parts[0].lower() == "lang":
                if parts[1] not in {"en", "ne", "hi", "auto"}:
                    self._set_status("Use /mic lang en, ne, hi, or auto.")
                    return
                self.speech_language = parts[1]
                if self._persist_settings():
                    self._set_status(f"Whisper language set to {self.speech_language}.")
            elif argument.strip():
                self.mic_target = argument.strip()[:120]
                if self._persist_settings():
                    self._set_status(f"PipeWire microphone target set to {self.mic_target}")
            else:
                self._device_list("input")
        elif command == "/memory":
            self._memory_worker()
        elif command == "/projects":
            self._projects_worker()
        elif command == "/clear":
            self.query_one("#messages", VerticalScroll).remove_children()
            self.stream_widget = self.stream_row = self.stream_actions = self.stream_play_button = self.stream_copy_button = None
        elif command == "/settings":
            self._add_message("BURITO", f"Voice responses: {'on' if self.speech_enabled else 'off'}; volume {self.speech_volume:.2f}; Whisper language {self.speech_language}. Use /voice on, /voice off, /voice volume 0.0-1.0, /mic lang en|ne|hi|auto, or /mic DEVICE.", "assistant")
        elif command == "/exit":
            self.exit()
        else:
            self._add_message("BURITO", "Unknown command. Use /help.", "assistant")

    @work(thread=True, exclusive=True)
    def _sessions_worker(self, query=""):
        if not self.allow_personal_records:
            return
        try:
            sessions = self.backend.request(f"/api/conversations?q={quote(query)}")
            self.call_from_thread(self._render_sessions, sessions.get("conversations", []))
        except RuntimeError as error:
            self.call_from_thread(self._set_status, str(error))

    @work(thread=True, exclusive=True)
    def _memory_worker(self):
        if not self.allow_personal_records:
            self.call_from_thread(self._set_status, "Personal memory is disabled in this isolated preview.")
            return
        try:
            records = self.backend.request("/api/memory").get("records", [])
            lines = [f"- **{row.get('category', 'memory')}** · {row.get('verification', 'unverified')} · {row.get('source', 'unknown')}\n  {row.get('content', '')}"
                     for row in records]
            self.call_from_thread(self._add_message, "BURITO", "\n".join(lines) or "No active memories.", "assistant")
        except RuntimeError as error:
            self.call_from_thread(self._set_status, str(error))

    @work(thread=True, exclusive=True)
    def _projects_worker(self):
        if not self.allow_personal_records:
            self.call_from_thread(self._set_status, "Personal projects are disabled in this isolated preview.")
            return
        try:
            projects = self.backend.request("/api/projects").get("projects", [])
            lines = []
            for project in projects:
                lines.append(f"- **{project.get('name', 'Project')}** ({project.get('status', 'unknown')})\n"
                             f"  Objective: {project.get('objective', '')}\n"
                             f"  Next: {'; '.join(project.get('next_actions', [])) or 'not recorded'}")
            self.call_from_thread(self._add_message, "BURITO", "\n".join(lines) or "No saved projects.", "assistant")
        except RuntimeError as error:
            self.call_from_thread(self._set_status, str(error))

    @work(thread=True, exclusive=True)
    def _resume_worker(self, conversation):
        if not self.allow_personal_records:
            return
        try:
            result = self.backend.request(f"/api/conversations/{conversation}")
            self.call_from_thread(self._resume, conversation, result)
        except RuntimeError as error:
            self.call_from_thread(self._set_status, str(error))

    def _resume(self, conversation, result):
        if self.turn_busy:
            self._set_status("Cancel the active response before switching conversations.")
            return
        self.conversation = conversation
        self.last_turn_id = None
        self.last_user_message = ""
        self._display_history(result)
        self._set_status(f"Resumed conversation · {result.get('title', conversation)}")

    @work(thread=True, exclusive=True)
    def _device_list(self, kind):
        try:
            result = subprocess.run(["wpctl", "status"], capture_output=True, text=True, timeout=5, check=True)
            self.call_from_thread(self._add_message, "BURITO", f"PipeWire {kind} devices (select the default with Ryoku audio settings):\n\n{result.stdout[:6000]}", "assistant")
        except (OSError, subprocess.SubprocessError) as error:
            self.call_from_thread(self._set_status, f"Could not list PipeWire devices: {error}")

    def action_toggle_recording(self):
        if self.record_process:
            self._stop_recording()
        else:
            self._start_recording()

    def _start_recording(self):
        if not shutil.which("pw-record"):
            self._set_status("Microphone capture unavailable: pw-record was not found.")
            return
        self._cancel_speech()
        self.record_dir = tempfile.TemporaryDirectory(prefix="burito-tui-audio-")
        path = Path(self.record_dir.name) / "capture.wav"
        try:
            command = ["pw-record", "--rate", "16000", "--channels", "1"]
            if self.mic_target:
                command.extend(["--target", self.mic_target])
            command.append(str(path))
            self.record_process = subprocess.Popen(command,
                                                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                                   stderr=subprocess.PIPE, start_new_session=True)
            self.record_path = path
            self.record_timer = self.set_timer(15, self._record_limit)
            self.record_started = time.monotonic()
            self.record_clock = self.set_interval(1, self._update_recording_clock)
            self._set_status("LISTENING · microphone recording is active · Ctrl+R stops, Esc cancels")
        except OSError as error:
            self.record_dir.cleanup()
            self.record_dir = self.record_process = None
            self._set_status(f"Could not start microphone: {error}")

    def _stop_recording(self, cancel=False):
        process = self.record_process
        if not process:
            return
        self.record_process = None
        if self.record_timer:
            self.record_timer.stop()
            self.record_timer = None
        self.record_started = None
        if getattr(self, "record_clock", None):
            self.record_clock.stop()
            self.record_clock = None
        self.query_one("#record-toggle", Button).label = "◉  Record"
        process.send_signal(signal.SIGINT)
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.terminate()
            process.wait(timeout=2)
        if cancel:
            self.record_dir.cleanup()
            self.record_dir = None
            self._set_status("Recording cancelled; temporary audio removed.")
            return
        self._transcribe_worker()

    def _record_limit(self):
        self.record_timer = None
        if self.record_process:
            self._set_status("Recording reached the 15-second limit; transcribing locally.")
            self._stop_recording()

    def _update_recording_clock(self):
        if self.record_process and self.record_started:
            elapsed = min(15, int(time.monotonic() - self.record_started))
            self.query_one("#record-toggle", Button).label = f"◉  {elapsed:02d}s"
            self._set_status(f"LISTENING · microphone recording · {elapsed:02d}/15 seconds · Ctrl+R stops, Esc cancels")

    @work(thread=True, exclusive=True)
    def _transcribe_worker(self):
        try:
            audio = self.record_path.read_bytes()
            if not audio:
                raise RuntimeError("No audio was captured.")
            request = Request(self.base_url + f"/api/transcribe?language={self.speech_language}", audio,
                              {"Content-Type": "audio/wav"}, method="POST")
            with urlopen(request, timeout=60) as response:
                result = json.loads(response.read(128_001))
            if not result.get("text", "").strip():
                raise RuntimeError("No speech was detected; nothing was sent.")
            self.call_from_thread(self._set_transcript, result["text"])
        except (OSError, ValueError, RuntimeError, HTTPError) as error:
            self.call_from_thread(self._set_status, f"Transcription failed: {error}")
        finally:
            if self.record_dir:
                self.record_dir.cleanup()
                self.record_dir = None

    def _set_transcript(self, text):
        self.query_one("#composer", Composer).text = text
        self.query_one("#composer", Composer).focus()
        self._set_status("Transcript ready to edit · press Enter to submit")

    def action_cancel_operation(self):
        if self.record_process:
            self._stop_recording(cancel=True)
        elif self.speech_cancel:
            self._cancel_speech()
            self._set_status("Speech cancelled; pending synthesis will be discarded.")
        elif self.request_id:
            request_id, self.request_id = self.request_id, None
            self.turn_busy = False
            self.stream_widget = self.stream_row = self.stream_actions = self.stream_play_button = self.stream_copy_button = None
            self._stop_worker(self.conversation, request_id)
            self._set_status("Cancellation requested from Eve.")
        else:
            self._set_status("Nothing active to cancel.")

    @work(thread=True, exclusive=True)
    def _stop_worker(self, conversation, request_id):
        try:
            self.backend.request("/api/stop", method="POST", data={"conversation": conversation, "requestId": request_id})
        except RuntimeError:
            pass

    def _cancel_speech(self):
        if self.speech_cancel:
            self.speech_cancel.set()
            self.speech_cancel = None
        process = self.play_process
        if process and process.poll() is None:
            process.terminate()

    def _start_speech(self, text):
        self._set_status("SPEAKING · synthesizing local Piper audio")
        if self.speech_cancel:
            self.speech_cancel.set()
        self.speech_cancel = threading.Event()
        self._speak_worker(text, self.speech_cancel, self.speech_volume)

    @work(thread=True, exclusive=True)
    def _speak_worker(self, text, cancelled, volume):
        if not shutil.which("pw-play"):
            self.call_from_thread(self._set_status, "Speaker playback unavailable: pw-play was not found.")
            return
        try:
            for sentence in speech_chunks(text):
                if cancelled.is_set():
                    return
                audio = self.backend.request("/api/synthesize", "POST", {"text": sentence}, timeout=60)
                if cancelled.is_set():
                    return
                if not audio.startswith(b"RIFF") or b"WAVE" not in audio[:16]:
                    raise RuntimeError("Speech service returned invalid WAV audio.")
                command = ["pw-play"]
                if self.speaker_target:
                    command.extend(["--target", self.speaker_target])
                command.extend(["--volume", str(volume), "-"])
                process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                           stderr=subprocess.PIPE, start_new_session=True)
                self.play_process = process
                if cancelled.is_set():
                    process.terminate()
                    return
                try:
                    process.communicate(input=audio, timeout=90)
                except subprocess.TimeoutExpired:
                    process.terminate()
                    process.wait(timeout=3)
                    if cancelled.is_set():
                        return
                    raise RuntimeError("Speaker playback timed out and was stopped.")
                if cancelled.is_set():
                    return
                if process.returncode:
                    raise RuntimeError("pw-play could not play the response; check the selected output device.")
            self.call_from_thread(self._set_status, "Speech playback completed (physical audibility is not confirmed).")
        except (RuntimeError, OSError, subprocess.SubprocessError) as error:
            if not cancelled.is_set():
                self.call_from_thread(self._set_status, f"Speech failed: {error}")
        finally:
            self.play_process = None
            if self.speech_cancel is cancelled:
                self.speech_cancel = None

    def action_command_palette(self):
        self.push_screen(CommandPalette(), self._palette_result)

    def _palette_result(self, value):
        if value:
            self._command(value)

    async def on_unmount(self):
        if self.request_id:
            try:
                self.backend.request("/api/stop", method="POST",
                                     data={"conversation": self.conversation, "requestId": self.request_id}, timeout=5)
            except RuntimeError:
                pass
        if self.speech_cancel:
            self.speech_cancel.set()
        if self.record_process:
            self._stop_recording(cancel=True)
        if self.play_process and self.play_process.poll() is None:
            self.play_process.terminate()
        if self.server_process and self.server_process.poll() is None:
            self.server_process.terminate()
            try:
                self.server_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.server_process.kill()

    def action_quit(self):
        self.exit()


def run(base_url="http://127.0.0.1:8765", model="burito-local:latest", context_tokens=8192):
    try:
        BuritoTUI(base_url, model, context_tokens, allow_personal_records=True).run()
    except ImportError as error:
        print(f"Native TUI dependency is missing. Install requirements/tui.lock in the managed environment: {error}", file=sys.stderr)
        return 1
    return 0
