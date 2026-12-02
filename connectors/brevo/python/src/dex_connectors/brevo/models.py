# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Typed Brevo contacts."""

from dataclasses import dataclass, field

from ._generated.models import AttributeChangeResult as AttributeChangeResult
from ._generated.models import AttributeEnumerationValue as AttributeEnumerationValue
from ._generated.models import AttributeIdentity as AttributeIdentity
from ._generated.models import AttributesList as AttributesList
from ._generated.models import Contact as Contact
from ._generated.models import ContactChangeResult as ContactChangeResult
from ._generated.models import ContactIdentity as ContactIdentity
from ._generated.models import ContactsList as ContactsList
from ._generated.models import CreateAttributeInput as CreateAttributeInput
from ._generated.models import CreateContactInput as CreateContactInput
from ._generated.models import CreateOrUpdateContactInput as CreateOrUpdateContactInput
from ._generated.models import CreateSenderInput as CreateSenderInput
from ._generated.models import DeleteAttributeInput as DeleteAttributeInput
from ._generated.models import DeleteContactInput as DeleteContactInput
from ._generated.models import DeleteSenderInput as DeleteSenderInput
from ._generated.models import EmailSendResult as EmailSendResult
from ._generated.models import GetContactInput as GetContactInput
from ._generated.models import ListAttributesInput as ListAttributesInput
from ._generated.models import ListContactsInput as ListContactsInput
from ._generated.models import ListSendersInput as ListSendersInput
from ._generated.models import SendEmailInput as SendEmailInput
from ._generated.models import SenderChangeResult as SenderChangeResult
from ._generated.models import SenderIdentity as SenderIdentity
from ._generated.models import SendersList as SendersList
from ._generated.models import SendTemplateEmailInput as SendTemplateEmailInput
from ._generated.models import UpdateAttributeInput as UpdateAttributeInput
from ._generated.models import UpdateContactInput as UpdateContactInput
from ._generated.models import UpdateSenderInput as UpdateSenderInput


@dataclass(frozen=True, slots=True)
class ContactWriteResult:
    """Saved contact email, whether Brevo created it, and the new ID when created."""

    email: str = ""
    created: bool = False
    id: int = field(default=0, metadata={"dex_json_omit_default": True})


CreateOrUpdateContactInput.__doc__ = (
    "Plain email address and uppercase Brevo attribute names, such as FNAME, with text values."
)
GetContactInput.__doc__ = "Plain email address of the contact."
Contact.__doc__ = "Brevo contact ID and email."
