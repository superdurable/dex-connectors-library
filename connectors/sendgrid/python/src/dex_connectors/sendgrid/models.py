# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public model names backed by Go-derived generated dataclasses."""

from ._generated.models import Contact as Contact
from ._generated.models import ContactIDInput as ContactIDInput
from ._generated.models import ContactJobOutput as ContactJobOutput
from ._generated.models import CreateListInput as CreateListInput
from ._generated.models import DeletedListOutput as DeletedListOutput
from ._generated.models import (
    GetStatsInput as GetStatsInput,
)
from ._generated.models import ListContactsInput as ListContactsInput
from ._generated.models import ListIDInput as ListIDInput
from ._generated.models import ListListsInput as ListListsInput
from ._generated.models import ListListsOutput as ListListsOutput
from ._generated.models import (
    ListTemplatesInput as ListTemplatesInput,
)
from ._generated.models import MarketingList as MarketingList
from ._generated.models import SearchContactsInput as SearchContactsInput
from ._generated.models import SearchContactsOutput as SearchContactsOutput
from ._generated.models import SendMailInput as SendMailInput
from ._generated.models import SendMailOutput as SendMailOutput
from ._generated.models import (
    StatsDay as StatsDay,
)
from ._generated.models import StatsOutput as StatsOutput
from ._generated.models import (
    Template as Template,
)
from ._generated.models import TemplatesOutput as TemplatesOutput
from ._generated.models import UpdateListInput as UpdateListInput
from ._generated.models import UpsertContactInput as UpsertContactInput

StatsOutput.__doc__ = "The returned daily global email statistics."
TemplatesOutput.__doc__ = (
    "One template page, the provider-reported count, and the next page token when supplied."
)

GetStatsInput.__doc__ = "Inclusive YYYY-MM-DD date range; a blank end date means today."
StatsDay.__doc__ = "One YYYY-MM-DD reporting date with its email request and delivered counts."
ListTemplatesInput.__doc__ = (
    "Generation (dynamic or legacy; blank is dynamic), page size 1-200 (zero is 100), and page token."
)
Template.__doc__ = "A transactional template's provider ID, name, and generation."
