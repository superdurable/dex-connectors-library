# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public Customer.io App API query models."""

from dataclasses import dataclass, field

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.models import CampaignsPage as CampaignsPage
from ._generated.models import CampaignSummary as CampaignSummary
from ._generated.models import CustomerLookupPage as CustomerLookupPage
from ._generated.models import GetCampaignInput as GetCampaignInput
from ._generated.models import GetCampaignMetricsInput as GetCampaignMetricsInput
from ._generated.models import GetCustomersByEmailInput as GetCustomersByEmailInput
from ._generated.models import ListCampaignsInput as ListCampaignsInput


@dataclass(frozen=True, slots=True)
class CampaignMetrics:
    """Numeric metric series indexed by metric name for one Customer.io campaign."""

    campaign_id: int = field(default=0, metadata={"dex_json_name": "campaignId"})
    """The requested campaign ID."""
    series: dict[str, tuple[int, ...]] | None = None
    """Counts for each metric in the requested interval order."""

    def __post_init__(self) -> None:
        # Dex decodes arrays nested inside maps as lists.
        if self.series is not None and any(not isinstance(counts, tuple) for counts in self.series.values()):
            object.__setattr__(self, "series", {name: tuple(counts) for name, counts in self.series.items()})
