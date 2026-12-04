# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from datetime import UTC, datetime
from typing import Any

from .timestamps import parse_go_datetime, validate_go_datetime

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# CreateEmailIdentityInput starts verification of one email address or domain.
@dataclass(frozen=True, slots=True)
class CreateEmailIdentityInput:
    # EmailIdentity is the address or domain to add under SES Console > Verified identities.
    email_identity: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailIdentity'})


setattr(CreateEmailIdentityInput, '__module__', 'dex_connectors.amazon_ses.models')


# CreatedEmailIdentity describes the identity accepted for verification.
@dataclass(frozen=True, slots=True)
class CreatedEmailIdentity:
    # Name is the email address or domain.
    name: str = ''
    # IdentityType is EMAIL_ADDRESS or DOMAIN.
    identity_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'identityType'})
    # VerifiedForSending is false until the verification link or DNS records are confirmed.
    verified_for_sending: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'verifiedForSending'})
    # DKIMTokens are public CNAME token values for domain verification, when SES supplies them.
    dkim_tokens: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'dkimTokens', 'dex_json_omit_default': True})


setattr(CreatedEmailIdentity, '__module__', 'dex_connectors.amazon_ses.models')


# GetEmailIdentityInput identifies one SES email identity in the configured Region.
@dataclass(frozen=True, slots=True)
class GetEmailIdentityInput:
    email_identity: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailIdentity'})


setattr(GetEmailIdentityInput, '__module__', 'dex_connectors.amazon_ses.models')


# EmailIdentityDetails returns the name and verification status of an SES email identity.
@dataclass(frozen=True, slots=True)
class EmailIdentityDetails:
    name: str = ''
    verification_status: str = _dataclass_field(default='', metadata={'dex_json_name': 'verificationStatus'})


setattr(EmailIdentityDetails, '__module__', 'dex_connectors.amazon_ses.models')


# ListEmailIdentitiesInput requests one page of regional identities.
@dataclass(frozen=True, slots=True)
class ListEmailIdentitiesInput:
    # NextToken continues a previous page; blank starts at the beginning.
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken', 'dex_json_omit_default': True})
    # PageSize is 1 to 1000; zero uses 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListEmailIdentitiesInput, '__module__', 'dex_connectors.amazon_ses.models')


# EmailIdentitySummary describes one identity returned by SES.
@dataclass(frozen=True, slots=True)
class EmailIdentitySummary:
    # Name is the email address or domain.
    name: str = ''
    # IdentityType is EMAIL_ADDRESS or DOMAIN.
    identity_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'identityType'})
    # VerificationStatus is the current SES verification state.
    verification_status: str = _dataclass_field(default='', metadata={'dex_json_name': 'verificationStatus'})
    # SendingEnabled reports whether SES permits this identity to send.
    sending_enabled: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'sendingEnabled'})


setattr(EmailIdentitySummary, '__module__', 'dex_connectors.amazon_ses.models')


# EmailIdentityPage is one bounded page and its continuation token.
@dataclass(frozen=True, slots=True)
class EmailIdentityPage:
    # Identities holds at most PageSize entries.
    identities: tuple[EmailIdentitySummary, ...] = ()
    # NextToken continues the listing; blank means the final page.
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'identities', _replace_nil_slices(self.identities, 1))


EmailIdentityPage.__annotations__['identities'] = tuple[EmailIdentitySummary, ...] | None
EmailIdentityPage.__dataclass_fields__['identities'].type = tuple[EmailIdentitySummary, ...] | None
setattr(EmailIdentityPage, '__module__', 'dex_connectors.amazon_ses.models')


# DeleteEmailIdentityInput names one email or domain identity to remove.
@dataclass(frozen=True, slots=True)
class DeleteEmailIdentityInput:
    # EmailIdentity is the exact identity shown under SES Verified identities.
    email_identity: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailIdentity'})


setattr(DeleteEmailIdentityInput, '__module__', 'dex_connectors.amazon_ses.models')


# DeletedEmailIdentity identifies the identity SES removed.
@dataclass(frozen=True, slots=True)
class DeletedEmailIdentity:
    # Name is the email address or domain.
    name: str = ''


setattr(DeletedEmailIdentity, '__module__', 'dex_connectors.amazon_ses.models')


# SendEmailInput sends one bounded plain text message from a verified identity.
@dataclass(frozen=True, slots=True)
class SendEmailInput:
    # FromEmailAddress is a verified SES sender shown under Verified identities.
    from_email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'fromEmailAddress'})
    # ToEmailAddress is the recipient address; sandbox accounts require a verified recipient.
    to_email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'toEmailAddress'})
    # Subject is the UTF-8 email subject, at most 998 bytes.
    subject: str = ''
    # TextBody is the UTF-8 plain text body, at most 100 KiB.
    text_body: str = _dataclass_field(default='', metadata={'dex_json_name': 'textBody'})


setattr(SendEmailInput, '__module__', 'dex_connectors.amazon_ses.models')


# SentEmail is the provider message identity returned after SES accepts the send.
@dataclass(frozen=True, slots=True)
class SentEmail:
    # MessageID is the SES message ID; it does not prove delivery.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})


setattr(SentEmail, '__module__', 'dex_connectors.amazon_ses.models')


# EmailTemplateContent is the subject and text and/or HTML body stored by SES.
@dataclass(frozen=True, slots=True)
class EmailTemplateContent:
    # Subject is a UTF-8 subject, at most 998 bytes, without a line break.
    subject: str = ''
    # Text is the UTF-8 plain text body; blank means no text part.
    text: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # HTML is the UTF-8 HTML body; blank means no HTML part.
    html: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(EmailTemplateContent, '__module__', 'dex_connectors.amazon_ses.models')


# CreateEmailTemplateInput names a new regional template and its complete content.
@dataclass(frozen=True, slots=True)
class CreateEmailTemplateInput:
    # TemplateName is the new template name.
    template_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateName'})
    # Content contains the subject and text and/or HTML body.
    content: EmailTemplateContent = _dataclass_field(default_factory=EmailTemplateContent)


setattr(CreateEmailTemplateInput, '__module__', 'dex_connectors.amazon_ses.models')


# EmailTemplate names one stored template and its complete content.
@dataclass(frozen=True, slots=True)
class EmailTemplate:
    # Name is the regional SES template name.
    name: str = ''
    # Content contains its subject and body parts.
    content: EmailTemplateContent = _dataclass_field(default_factory=EmailTemplateContent)


setattr(EmailTemplate, '__module__', 'dex_connectors.amazon_ses.models')


# GetEmailTemplateInput names one regional SES template.
@dataclass(frozen=True, slots=True)
class GetEmailTemplateInput:
    # TemplateName is the exact template name in the SES Console.
    template_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateName'})


setattr(GetEmailTemplateInput, '__module__', 'dex_connectors.amazon_ses.models')


# ListEmailTemplatesInput requests one bounded page of regional template names.
@dataclass(frozen=True, slots=True)
class ListEmailTemplatesInput:
    # NextToken resumes a previous page; blank starts at the beginning.
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken', 'dex_json_omit_default': True})
    # PageSize is 1 to 100; zero uses 10.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListEmailTemplatesInput, '__module__', 'dex_connectors.amazon_ses.models')


# EmailTemplateSummary identifies one template and its creation time.
@dataclass(frozen=True, slots=True)
class EmailTemplateSummary:
    # Name is the template name.
    name: str = ''
    # CreatedAt is the SES creation timestamp.
    created_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'createdAt', 'dex_json_format': 'rfc3339'})

    def __post_init__(self) -> None:
        if isinstance(self.created_at, str):
            object.__setattr__(self, 'created_at', parse_go_datetime(self.created_at, 'created_at'))
        elif self.created_at is not None:
            validate_go_datetime(self.created_at, 'created_at')


setattr(EmailTemplateSummary, '__module__', 'dex_connectors.amazon_ses.models')


# EmailTemplatePage is one bounded page and its continuation token.
@dataclass(frozen=True, slots=True)
class EmailTemplatePage:
    # Templates holds at most PageSize entries.
    templates: tuple[EmailTemplateSummary, ...] = ()
    # NextToken continues the listing; blank means the final page.
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'templates', _replace_nil_slices(self.templates, 1))


EmailTemplatePage.__annotations__['templates'] = tuple[EmailTemplateSummary, ...] | None
EmailTemplatePage.__dataclass_fields__['templates'].type = tuple[EmailTemplateSummary, ...] | None
setattr(EmailTemplatePage, '__module__', 'dex_connectors.amazon_ses.models')


# UpdateEmailTemplateInput replaces one stored template's complete content.
@dataclass(frozen=True, slots=True)
class UpdateEmailTemplateInput:
    # TemplateName is the exact regional template name.
    template_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateName'})
    # Content replaces the subject and both optional body parts.
    content: EmailTemplateContent = _dataclass_field(default_factory=EmailTemplateContent)


setattr(UpdateEmailTemplateInput, '__module__', 'dex_connectors.amazon_ses.models')


# DeleteEmailTemplateInput names one stored template to remove.
@dataclass(frozen=True, slots=True)
class DeleteEmailTemplateInput:
    # TemplateName is the exact regional template name.
    template_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateName'})


setattr(DeleteEmailTemplateInput, '__module__', 'dex_connectors.amazon_ses.models')


# DeletedEmailTemplate identifies a removed or already absent template.
@dataclass(frozen=True, slots=True)
class DeletedEmailTemplate:
    # Name is the template name.
    name: str = ''


setattr(DeletedEmailTemplate, '__module__', 'dex_connectors.amazon_ses.models')


# SendTemplatedEmailInput sends a stored SES template with JSON variables.
@dataclass(frozen=True, slots=True)
class SendTemplatedEmailInput:
    # FromEmailAddress is a verified SES sender.
    from_email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'fromEmailAddress'})
    # ToEmailAddress is the recipient; sandbox accounts require a verified recipient.
    to_email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'toEmailAddress'})
    # TemplateName is the stored template name in the connection Region.
    template_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateName'})
    # TemplateData maps placeholder names to text values; blank sends an empty JSON object.
    template_data: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_name': 'templateData', 'dex_json_omit_default': True})


setattr(SendTemplatedEmailInput, '__module__', 'dex_connectors.amazon_ses.models')


# CustomVerificationEmailTemplate is the complete regional verification message.
@dataclass(frozen=True, slots=True)
class CustomVerificationEmailTemplate:
    # Name identifies the custom verification template.
    name: str = ''
    # FromEmailAddress is the verified sender address.
    from_email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'fromEmailAddress'})
    # Subject is the verification email subject.
    subject: str = ''
    # Content is the UTF-8 verification email body.
    content: str = ''
    # SuccessRedirectionURL receives a successfully verified recipient.
    success_redirection_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'successRedirectionURL'})
    # FailureRedirectionURL receives an unsuccessfully verified recipient.
    failure_redirection_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'failureRedirectionURL'})


setattr(CustomVerificationEmailTemplate, '__module__', 'dex_connectors.amazon_ses.models')


# CreateCustomVerificationEmailTemplateInput supplies a complete new template.
@dataclass(frozen=True, slots=True)
class CreateCustomVerificationEmailTemplateInput:
    # Template includes the new name, sender, subject, content, and redirect URLs.
    template: CustomVerificationEmailTemplate = _dataclass_field(default_factory=CustomVerificationEmailTemplate)


setattr(CreateCustomVerificationEmailTemplateInput, '__module__', 'dex_connectors.amazon_ses.models')


# GetCustomVerificationEmailTemplateInput names one regional template.
@dataclass(frozen=True, slots=True)
class GetCustomVerificationEmailTemplateInput:
    # TemplateName is the exact name in SES.
    template_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateName'})


setattr(GetCustomVerificationEmailTemplateInput, '__module__', 'dex_connectors.amazon_ses.models')


# ListCustomVerificationEmailTemplatesInput requests one regional list page.
@dataclass(frozen=True, slots=True)
class ListCustomVerificationEmailTemplatesInput:
    # NextToken resumes a previous page; blank starts at the beginning.
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken', 'dex_json_omit_default': True})
    # PageSize is 1 to 50; zero uses 10.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListCustomVerificationEmailTemplatesInput, '__module__', 'dex_connectors.amazon_ses.models')


# CustomVerificationEmailTemplateSummary is metadata from a list page.
@dataclass(frozen=True, slots=True)
class CustomVerificationEmailTemplateSummary:
    # Name identifies the custom verification template.
    name: str = ''
    # FromEmailAddress is the verified sender address.
    from_email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'fromEmailAddress'})
    # Subject is the verification email subject.
    subject: str = ''
    # SuccessRedirectionURL receives a successfully verified recipient.
    success_redirection_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'successRedirectionURL'})
    # FailureRedirectionURL receives an unsuccessfully verified recipient.
    failure_redirection_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'failureRedirectionURL'})


setattr(CustomVerificationEmailTemplateSummary, '__module__', 'dex_connectors.amazon_ses.models')


# CustomVerificationEmailTemplatePage holds one bounded page of summaries.
@dataclass(frozen=True, slots=True)
class CustomVerificationEmailTemplatePage:
    # Templates contains at most PageSize summaries.
    templates: tuple[CustomVerificationEmailTemplateSummary, ...] = ()
    # NextToken continues the listing; blank means the final page.
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'templates', _replace_nil_slices(self.templates, 1))


CustomVerificationEmailTemplatePage.__annotations__['templates'] = tuple[CustomVerificationEmailTemplateSummary, ...] | None
CustomVerificationEmailTemplatePage.__dataclass_fields__['templates'].type = tuple[CustomVerificationEmailTemplateSummary, ...] | None
setattr(CustomVerificationEmailTemplatePage, '__module__', 'dex_connectors.amazon_ses.models')


# UpdateCustomVerificationEmailTemplateInput replaces one template completely.
@dataclass(frozen=True, slots=True)
class UpdateCustomVerificationEmailTemplateInput:
    # Template is the full replacement, including its existing name.
    template: CustomVerificationEmailTemplate = _dataclass_field(default_factory=CustomVerificationEmailTemplate)


setattr(UpdateCustomVerificationEmailTemplateInput, '__module__', 'dex_connectors.amazon_ses.models')


# DeleteCustomVerificationEmailTemplateInput names one regional template.
@dataclass(frozen=True, slots=True)
class DeleteCustomVerificationEmailTemplateInput:
    # TemplateName is the exact template name in SES.
    template_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateName'})


setattr(DeleteCustomVerificationEmailTemplateInput, '__module__', 'dex_connectors.amazon_ses.models')


# SendCustomVerificationEmailInput requests one verification email.
@dataclass(frozen=True, slots=True)
class SendCustomVerificationEmailInput:
    # EmailAddress is the recipient to verify.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})
    # TemplateName is the existing custom verification template.
    template_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateName'})
    # ConfigurationSetName is optional; blank uses the account default.
    configuration_set_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'configurationSetName', 'dex_json_omit_default': True})


setattr(SendCustomVerificationEmailInput, '__module__', 'dex_connectors.amazon_ses.models')
