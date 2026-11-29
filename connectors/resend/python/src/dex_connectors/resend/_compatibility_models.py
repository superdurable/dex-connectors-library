# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Historical Resend record constructors used by nested generated models."""

from dataclasses import InitVar, dataclass, field


@dataclass(frozen=True, slots=True)
class Email:
    """Stored Resend email summary; created_at is Resend's timestamp text."""

    id: str = ""
    from_address: str = field(default="", metadata={"dex_json_name": "from"})
    to: tuple[str, ...] = ()
    subject: str = ""
    created_at: str = ""
    from_: InitVar[str | None] = None

    def __post_init__(self, from_: str | None) -> None:
        """Accept the generated provider field name as an alternative to from_address."""
        if from_ is not None:
            if self.from_address and self.from_address != from_:
                raise ValueError("conflicting Resend sender addresses")
            object.__setattr__(self, "from_address", from_)


@dataclass(frozen=True, slots=True)
class SendEmailInput:
    """One HTML email; the sender address must be on a domain verified in Resend."""

    from_address: str = field(default="", metadata={"dex_json_name": "from"})
    to: tuple[str, ...] = ()
    subject: str = ""
    html: str = ""
