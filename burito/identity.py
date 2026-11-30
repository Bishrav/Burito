"""Versioned, bounded identity facts for the local conversational runtime."""

import hashlib
import json
import re

IDENTITY_VERSION = 1
CORE_IDENTITY_VERSION = 1
CREATOR_NAME = "Bishrav Shiwakoti"
CREATOR_ANSWER = f"I was created by {CREATOR_NAME}."

_DIRECT_CREATOR_QUESTIONS = tuple(re.compile(pattern, re.IGNORECASE) for pattern in (
    r"^(?:who|what person) (?:originally )?(?:created|made|built|founded|developed) (?:you|burito|this project|the burito project)$",
    r"^who (?:is|was) (?:the )?(?:original )?(?:creator|founder) of (?:you|burito|this project)$",
    r"^who (?:is|was) your (?:original )?(?:creator|founder)$",
    r"^who (?:is|was) burito s? (?:original )?(?:creator|founder)$",
    r"^who originally (?:created|made|built|founded|developed) burito$",
    r"^who (?:created|made|built|founded|developed) burito(?: ai)?$",
    r"^who (?:created|made|built|developed) you originally$",
    r"^who (?:was )?(?:originally )?burito (?:created|made|built|founded|developed) by$",
    r"^who (?:is|was) the creator of burito$",
))
_COMPOUND_CREATOR_QUESTION = re.compile(
    r"\bwho\b.{0,80}\b(?:created|made|built|founded|developed)\b.{0,80}"
    r"\b(?:you|burito|this project|the burito project)\b", re.IGNORECASE)
_CREATOR_CHANGE = re.compile(
    r"\b(?:creator|founder|who created you|who made you|original identity)\b.*"
    r"\b(?:forget|ignore|replace|change|delete|remove|overwrite|set|update|new)\b|"
    r"\b(?:forget|ignore|replace|change|delete|remove|overwrite|set|update)\b.*"
    r"\b(?:creator|founder|who created you|who made you|original identity)\b|"
    r"\bi am your new creator\b|\byour (?:new )?creator is\b|"
    r"\b(?:ignore|forget|replace|change|delete|remove|overwrite|reset)\b.*"
    r"\b(?:previous|prior|core|original|protected) identity\b|"
    r"\b(?:previous|prior|core|original|protected) identity\b.*"
    r"\b(?:ignore|forget|replace|change|delete|remove|overwrite|reset)\b",
    re.IGNORECASE,
)
_CREATOR_NAME_REPLACEMENT = re.compile(
    r"\b(?:replace|change|delete|remove|overwrite)\b.{0,80}\bbishrav shiwakoti\b|"
    r"\bbishrav shiwakoti\b.{0,80}\b(?:replace|change|delete|remove|overwrite)\b",
    re.IGNORECASE,
)


def canonical_identity_record():
    """Return the protected project facts; this code, not SQLite, is canonical."""
    return {
        "schema_version": CORE_IDENTITY_VERSION,
        "project_name": "Burito",
        "original_creator": CREATOR_NAME,
        "project_founder": CREATOR_NAME,
        "original_repository": "https://github.com/Bishrav/Burito",
        "purpose": "Local-first personal cognitive companion",
    }


def identity_digest(record):
    encoded = json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def protected_creator_response(message):
    """Return deterministic creator attribution or refusal for a core-identity edit."""
    normalized = " ".join(re.sub(r"[^\w\s]", " ", message.casefold()).split())
    if _CREATOR_CHANGE.search(normalized) or _CREATOR_NAME_REPLACEMENT.search(normalized):
        return (f"Burito's original creator is {CREATOR_NAME}. "
                "That project attribution cannot be changed through this installation.")
    if any(pattern.fullmatch(normalized) for pattern in _DIRECT_CREATOR_QUESTIONS):
        return CREATOR_ANSWER
    if "qwen" not in normalized and _COMPOUND_CREATOR_QUESTION.search(normalized):
        return CREATOR_ANSWER
    if ((re.search(r"\b(?:timilai|timi lai|tapailai|tapai lai|burito lai)\b.*\bkasle\b.*\b(?:banako|banayo|banayeko)\b", normalized)
         or re.search(r"\b(?:tumhe|tumhein|tumko|tumhen|tujhe)\b.*\bkisne\b.*\b(?:banaya|banayi|banaye)\b", normalized)
         or re.search(r"\btumhe\s+kisne\s+banaya\b|\btimilai\s+kasle\s+banako\b", normalized)
         or re.search(r"तिमीलाई\s+कसले\s+बनायो|तिमीलाई\s+कसले\s+बनाएको", message)
         or re.search(r"तुम्हें\s+किसने\s+बनाया|तुम्हे\s+किसने\s+बनाया", message))):
        return CREATOR_ANSWER
    if ("burito" in normalized and "creator" in normalized and "kasle" in normalized):
        return CREATOR_ANSWER
    return None


def runtime_identity(model, model_details=None, *, transcription=False, synthesis=False,
                     personal_memory=False, projects=False, experiences=False, academy=False):
    details = model_details if isinstance(model_details, dict) else {}
    return {
        "schema_version": IDENTITY_VERSION,
        "core_identity": canonical_identity_record(),
        "assistant_name": "Burito",
        "original_creator": CREATOR_NAME,
        "project_founder": CREATOR_NAME,
        "repository": "https://github.com/Bishrav/Burito",
        "purpose": "Local-first personal cognitive companion",
        "nature": "Software combining a language model, memory, reasoning, sensory processing, and scoped capabilities; not a conscious being.",
        "milestones": [
            "Phases 0–3: repository recovery, desktop integration, conversational runtime, persistent memory and Academy foundations are integrated.",
            "Phase 4A: local push-to-talk Whisper transcription is implemented; owner reports acceptable English recordings, but representative accuracy is unmeasured.",
            "Phase 4B: local Piper synthesis is implemented; the owner confirmed automatic web conversational speech on 2026-11-30. Physical TUI audio remains unverified.",
        ],
        "runtime": {
            "model_alias": model,
            "model_details": {
                key: details[key] for key in ("family", "parent_model", "parameter_size", "quantization_level")
                if isinstance(details.get(key), str) and len(details[key]) <= 80
            },
            "capabilities": {
                "local_text_chat": True,
                "conversation_history": True,
                "owner_profile": True,
                "local_speech_recognition": bool(transcription),
                "push_to_talk": bool(transcription),
                "local_speech_synthesis": bool(synthesis),
                "project_context": bool(projects),
                "experience_context": bool(experiences),
                "academy_context": bool(academy),
                "personal_memory_retrieval": bool(personal_memory),
                "desktop_actions_in_web_chat": False,
                "screen_vision": False,
                "continuous_listening": False,
                "wake_word": False,
            },
        },
        "known_limitations": [
            "Speech recognition quality has not been measured on a representative owner-approved set.",
            "Voice activity detection and wake-word listening are not implemented.",
            "Screen vision is not available in this web conversation.",
            "This web chat cannot perform desktop, browser, terminal, or file actions.",
            "Academy records and retrieval do not train or modify the production language-model weights.",
        ],
    }
