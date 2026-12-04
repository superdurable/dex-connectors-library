# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public model names backed by Go-derived generated dataclasses."""

from ._generated.models import ActivateBounceInput as ActivateBounceInput
from ._generated.models import Bounce as Bounce
from ._generated.models import BouncePage as BouncePage
from ._generated.models import CreateSuppressionInput as CreateSuppressionInput
from ._generated.models import CreateTemplateInput as CreateTemplateInput
from ._generated.models import DeletedTemplate as DeletedTemplate
from ._generated.models import DeleteSuppressionInput as DeleteSuppressionInput
from ._generated.models import DeleteTemplateInput as DeleteTemplateInput
from ._generated.models import GetBounceInput as GetBounceInput
from ._generated.models import GetInboundMessageDetailsInput as GetInboundMessageDetailsInput
from ._generated.models import (
    GetMessageDetailsInput as GetMessageDetailsInput,
)
from ._generated.models import GetTemplateInput as GetTemplateInput
from ._generated.models import InboundMessage as InboundMessage
from ._generated.models import InboundMessageAction as InboundMessageAction
from ._generated.models import InboundMessageActionInput as InboundMessageActionInput
from ._generated.models import InboundMessagePage as InboundMessagePage
from ._generated.models import ListBouncesInput as ListBouncesInput
from ._generated.models import ListInboundMessagesInput as ListInboundMessagesInput
from ._generated.models import (
    ListOutboundMessagesInput as ListOutboundMessagesInput,
)
from ._generated.models import ListSuppressionsInput as ListSuppressionsInput
from ._generated.models import ListTemplatesInput as ListTemplatesInput
from ._generated.models import (
    MessageDetails as MessageDetails,
)
from ._generated.models import MessagePage as MessagePage
from ._generated.models import SendEmailInput as SendEmailInput
from ._generated.models import SendEmailWithTemplateInput as SendEmailWithTemplateInput
from ._generated.models import SentEmail as SentEmail
from ._generated.models import Suppression as Suppression
from ._generated.models import SuppressionAction as SuppressionAction
from ._generated.models import SuppressionPage as SuppressionPage
from ._generated.models import Template as Template
from ._generated.models import TemplatePage as TemplatePage
from ._generated.models import UpdateTemplateInput as UpdateTemplateInput

MessagePage.__doc__ = "One page of outbound messages and Postmark's total match count."

ListOutboundMessagesInput.__doc__ = (
    "One page of outbound messages; count zero means 50, and count plus offset is at most 10,000."
)
GetMessageDetailsInput.__doc__ = "Postmark outbound message ID."
MessageDetails.__doc__ = "Outbound message summary with Postmark's delivery status text."
