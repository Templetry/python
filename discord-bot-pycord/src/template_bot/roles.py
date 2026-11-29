"""Which roles members may give themselves with `/role`.

A server admin opts roles in through `/settings self_role_add`; nothing is
self-assignable by default. The opt-in list lives in the per-guild store, and
a role carrying a privileged permission can never be put on it, so a member
cannot talk their way into moderation or admin rights.
"""

from typing import Any

from . import storage

SELF_ROLES_KEY = "self_role_ids"

# Any of these on a role makes it unsafe to hand out on request.
PRIVILEGED_PERMISSIONS = (
    "administrator",
    "manage_guild",
    "manage_roles",
    "manage_channels",
    "manage_webhooks",
    "manage_messages",
    "manage_nicknames",
    "manage_emojis",
    "manage_threads",
    "kick_members",
    "ban_members",
    "moderate_members",
    "mention_everyone",
    "view_audit_log",
)


def unsafe_reason(role: Any) -> str | None:
    """Why `role` can never be self-assignable, or None if it can be."""
    if role.is_default():
        return "@everyone cannot be handed out."
    if role.managed:
        return "That role is managed by an integration."
    privileged = [p for p in PRIVILEGED_PERMISSIONS if getattr(role.permissions, p, False)]
    if privileged:
        return f"That role has privileged permissions ({', '.join(privileged)})."
    return None


def self_role_ids(guild_id: int) -> list[int]:
    return list(storage.get(guild_id, SELF_ROLES_KEY, []))


def is_self_assignable(guild_id: int, role: Any) -> bool:
    """True only for a role an admin opted in that is still safe to hand out."""
    return role.id in self_role_ids(guild_id) and unsafe_reason(role) is None


def add_self_role(guild_id: int, role: Any) -> str | None:
    """Opt `role` in. Returns the refusal reason, or None when it was added."""
    reason = unsafe_reason(role)
    if reason is not None:
        return reason
    ids = self_role_ids(guild_id)
    if role.id not in ids:
        ids.append(role.id)
        storage.set(guild_id, SELF_ROLES_KEY, ids)
    return None


def remove_self_role(guild_id: int, role_id: int) -> bool:
    ids = self_role_ids(guild_id)
    if role_id not in ids:
        return False
    ids.remove(role_id)
    storage.set(guild_id, SELF_ROLES_KEY, ids)
    return True
