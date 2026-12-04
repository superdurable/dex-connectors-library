# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public Search Console models generated from the Go contract."""

from dataclasses import dataclass, field

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.models import GetSiteInput as GetSiteInput
from ._generated.models import GetSitemapInput as GetSitemapInput
from ._generated.models import IndexStatusResult as IndexStatusResult
from ._generated.models import InspectURLInput as InspectURLInput
from ._generated.models import ListSitemapsInput as ListSitemapsInput
from ._generated.models import ListSitesInput as ListSitesInput
from ._generated.models import QuerySearchAnalyticsInput as QuerySearchAnalyticsInput
from ._generated.models import SearchAnalyticsResult as SearchAnalyticsResult
from ._generated.models import SearchAnalyticsRow as SearchAnalyticsRow
from ._generated.models import Site as Site
from ._generated.models import SitesPage as SitesPage
from ._generated.models import URLInspectionResult as URLInspectionResult


@dataclass(frozen=True, slots=True)
class Sitemap:
    """Submitted sitemap metadata. Error and warning counts are nullable signed 64-bit integers."""

    path: str = ""
    type: str = field(default="", metadata={"dex_json_omit_default": True})
    last_submitted: str = field(
        default="", metadata={"dex_json_name": "lastSubmitted", "dex_json_omit_default": True}
    )
    last_downloaded: str = field(
        default="", metadata={"dex_json_name": "lastDownloaded", "dex_json_omit_default": True}
    )
    is_pending: bool = field(
        default=False, metadata={"dex_json_name": "isPending", "dex_json_omit_default": True}
    )
    is_sitemaps_index: bool = field(
        default=False, metadata={"dex_json_name": "isSitemapsIndex", "dex_json_omit_default": True}
    )
    errors: int | None = field(default=None, metadata={"dex_json_omit_default": True})
    warnings: int | None = field(default=None, metadata={"dex_json_omit_default": True})


@dataclass(frozen=True, slots=True)
class SitemapsPage:
    """Sitemaps in provider order."""

    sitemaps: tuple[Sitemap, ...] = ()
