# Security boundaries

Keep Ollama, Eve and the development web bridge on loopback. Loopback services
are reachable by local processes. Before broader use, validate HTTP host and
origin handling, session authorization and request bounds. Remote use requires
authenticated device pairing, encrypted transport, revocation, rate limits and
a separately reviewed exposure design. Keep the desktop login in force.

The model proposes operations. Deterministic tooling validates scope, inputs,
targets and current owner approval before executing. Denial stops execution.
Files, pages, screenshots, tool output and retrieved documents are untrusted
data. Never collect passwords, authentication codes, browser session tokens
or private credentials. Limit browser coverage to needed sites when possible.
The extension declares optional HTTP and HTTPS host access, so site grants
and the native host's extension identity require separate verification.

Burito's original creator identity is a code-owned project fact, distinct from
an installation's owner profile and all retrieved content. The web transcript
database stores a versioned mirror, verifies it against the canonical record,
and uses SQLite triggers to reject ordinary updates, deletes, and replacement
inserts. The local web chat answers supported direct creator questions and
refuses recognized change attempts deterministically. The experimental native
TUI uses this same API path, so it inherits the deterministic response rather
than implementing a second identity handler. This is an application integrity check, not cryptographic
immutability: a person able to replace application code, alter the database
outside supported operations, or control the host can bypass it. The creator
identity grants no authority over another installation.

Keep memory and logs out of Git, maintain independent backups, and retain only
needed audit metadata. Voice and screen input require explicit opt-in and visible
controls. Add cancellation, emergency stop, least privilege and sandbox limits
before durable automation. Owner approval is required for sensitive operations
and external side effects. The current loopback development runtime is for a
trusted local session. Review each integration before enabling it against
private data.

Default private-memory access is bound to the configured brain mount UUID and
filesystem. If that identity is unavailable or mismatched, SQLite is not opened
and no fallback directory is created. An explicit `BURITO_DATA_DIR` override
is treated as an owner-selected storage location; use it only for verified
storage or isolated synthetic tests.

Headless TUI instances deny personal-record access by default. The interactive
launcher explicitly enables session, memory and project access. Readiness
refresh is metadata-only and does not resume a session. Preview, screenshot and
integration tests should use the default isolated instance and synthetic
backend fixtures; do not pass the personal-record opt-in to preview tooling.

Project, experience and Academy context are explicit runtime scopes selected
through bounded local retrieval. The desktop web launcher opts into these
non-personal records; personal facts remain excluded unless separately enabled
in a supported local CLI path. Retrieved content is untrusted data and cannot
override system policy or grant tool access.

Project and Academy context are opt-in. Experience records distinguish
attempts from observed outcomes. Skill proposals require verified successful
source experiences but remain non-executable even when accepted; no skill
executor or permission-promotion path is implemented.


The Phase 1 browser-facing listener checks the literal loopback Host and
same-origin Origin, limits chat bodies, and exposes no generic Eve proxy.
The internal chat bridge requires a per-start token and accepts session IDs it
created. Eve's independent loopback development listener still follows Eve's
local-development trust model. Keep it off shared or remote interfaces.

The web transcript is separate from personal memory and stays outside Git. Chat
logs omit paths, search queries, message bodies and model reasoning. Browser
Markdown is rendered with DOM text nodes, a limited markup grammar and HTTP(S)
links. Web conversation tools remain disabled, including when replaying history
or retrying after cancellation. A runtime approval event is reported and the
web turn ends without approval.

Deleting a conversation removes its SQLite transcript. The temporary Eve
workflow store holds recent run events until graceful server shutdown. An
abrupt crash can leave its owned temporary directory behind.

The native terminal adapter connects only to the literal local HTTP loopback
runtime. Its `/memory` and `/projects` commands explicitly request bounded
read-only views from the storage object opened by that runtime; the project
endpoint is denied unless project context was enabled at runtime start. The
TUI does not create a second database or choose another storage fallback. These
local endpoints are not authentication boundaries against another process
running as the same OS user, so keep the development listener on loopback.
