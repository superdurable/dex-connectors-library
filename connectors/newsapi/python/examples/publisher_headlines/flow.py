# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Find news publishers and read their current headlines through NewsAPI."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.newsapi import (
    ArticlePage,
    Connection,
    GetTopHeadlinesInput,
    ListSourcesInput,
    SourcesPage,
    new_get_top_headlines_step,
    new_list_sources_step,
)

CONNECTION_NAME = "newsapi"
HEADLINES = dex.Attribute("newsapi-publisher-headlines", ArticlePage)


@dataclass(frozen=True)
class PublisherFilters:
    """Select publishers by optional country, language, and category."""

    country: str = ""
    language: str = ""
    category: str = ""


@dataclass(frozen=True)
class Publishers:
    """Provider source IDs for a single headline request."""

    sources: tuple[str, ...] = ()


def _list_input(filters: PublisherFilters) -> ListSourcesInput:
    return ListSourcesInput(category=filters.category, language=filters.language, country=filters.country)


def _headline_input(publishers: Publishers) -> GetTopHeadlinesInput:
    return GetTopHeadlinesInput(sources=publishers.sources)


# dex:group group-id:newsapi group-label:"NewsAPI"
# dex:explanation text:"Start the publisher search with the supplied filters."
class _Start(dex.Step[PublisherFilters]):
    def get_step_type(self) -> str:
        return "FindNewsPublishers"

    def execute(self, context: dex.Context, input: PublisherFilters) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ListNewsSources"), input)


# dex:group group-id:newsapi group-label:"NewsAPI"
# dex:explanation text:"Choose up to twenty publisher IDs for the headline request."
class _ChoosePublishers(dex.Step[QueryResult[SourcesPage]]):
    def get_step_type(self) -> str:
        return "ChooseNewsPublishers"

    def execute(self, context: dex.Context, input: QueryResult[SourcesPage]) -> dex.StepDecision:
        source_ids = tuple(source.id for source in input.value.sources if source.id)[:20]
        if not source_ids:
            empty_page = ArticlePage(page=1)
            HEADLINES.set(context, empty_page)
            return dex.graceful_complete(empty_page)
        return dex.go_to(dex.StepRef("GetPublisherHeadlines"), Publishers(source_ids))


# dex:group group-id:newsapi group-label:"NewsAPI"
# dex:explanation text:"Persist the article page and return it to the caller."
class _Complete(dex.Step[QueryResult[ArticlePage]]):
    def get_step_type(self) -> str:
        return "RecordPublisherHeadlines"

    def execute(self, context: dex.Context, input: QueryResult[ArticlePage]) -> dex.StepDecision:
        HEADLINES.set(context, input.value)
        return dex.graceful_complete(input.value)


class PublisherHeadlinesFlow(dex.Flow[PublisherFilters]):
    """Return the first page of headlines from up to twenty matching publishers."""

    def __init__(self, connection: Connection) -> None:
        self._start = _Start()
        self._choose = _ChoosePublishers()
        self._complete = _Complete()
        self._list = new_list_sources_step(
            step_type="ListNewsSources",
            step_input_type=PublisherFilters,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_list_input,
            listed=self._choose,
            annotations={
                "groupId": "newsapi",
                "groupLabel": "NewsAPI",
                "explanation": "Find NewsAPI publishers matching the requested filters.",
            },
        )
        self._headlines = new_get_top_headlines_step(
            step_type="GetPublisherHeadlines",
            step_input_type=Publishers,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_headline_input,
            found=self._complete,
            annotations={
                "groupId": "newsapi",
                "groupLabel": "NewsAPI",
                "explanation": "Read the current headlines from the selected publishers.",
            },
        )

    def get_flow_type(self) -> str:
        """Return this Flow's stable Dex identity."""
        return "NewsAPIPublisherHeadlinesPython"

    def get_steps(self) -> dex.StepList[PublisherFilters]:
        """Register source lookup, source selection, and headline retrieval."""
        return dex.StepList.start_step(self._start).other_steps(
            self._list, self._choose, self._headlines, self._complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Store the completed article page for subsequent reads."""
        return dex.PersistenceSchema.of(HEADLINES)
