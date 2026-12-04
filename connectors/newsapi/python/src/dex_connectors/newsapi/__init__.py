# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""NewsAPI Query operation for Dex connector Steps."""

from ._generated.definitions import FOUND, GET_TOP_HEADLINES_DEFINITION, LIST_SOURCES_DEFINITION, LISTED
from .client import (
    CONNECTOR_ID,
    DEFECT,
    INVALID_RESPONSE,
    PROVIDER_REJECTED,
    SEARCH_ARTICLES_DEFINITION,
    SEARCHED,
    Client,
    Config,
    Credentials,
    GetTopHeadlinesOperation,
    ListSourcesOperation,
    SearchArticlesOperation,
)
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    Article,
    ArticlePage,
    ArticleSource,
    GetTopHeadlinesInput,
    ListSourcesInput,
    NewsSource,
    SearchArticlesInput,
    SourcesPage,
)
from .steps import new_get_top_headlines_step, new_list_sources_step, new_search_articles_step

__all__ = [
    "GetTopHeadlinesOperation",
    "ListSourcesOperation",
    "GetTopHeadlinesInput",
    "ListSourcesInput",
    "SourcesPage",
    "NewsSource",
    "GET_TOP_HEADLINES_DEFINITION",
    "LIST_SOURCES_DEFINITION",
    "FOUND",
    "LISTED",
    "new_get_top_headlines_step",
    "new_list_sources_step",
    "Article",
    "ArticlePage",
    "ArticleSource",
    "Client",
    "Connection",
    "Config",
    "Credentials",
    "SearchArticlesInput",
    "SearchArticlesOperation",
    "new_search_articles_step",
    "new_connection",
    "new_connection_with_operations",
    "new_project_connection",
    "SEARCH_ARTICLES_DEFINITION",
    "SEARCHED",
    "PROVIDER_REJECTED",
    "INVALID_RESPONSE",
    "DEFECT",
    "CONNECTOR_ID",
]
