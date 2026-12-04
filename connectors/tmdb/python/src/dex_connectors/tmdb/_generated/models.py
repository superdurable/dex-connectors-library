# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# SearchMoviesInput searches movie titles.
@dataclass(frozen=True, slots=True)
class SearchMoviesInput:
    # Query is the provider search expression.
    query: str = ''
    # Page is the one-based movie search page.
    page: int = 0


setattr(SearchMoviesInput, '__module__', 'dex_connectors.tmdb.models')


# Movie contains selected public movie fields.
@dataclass(frozen=True, slots=True)
class Movie:
    # ID is the provider's stable resource identifier.
    id: int = 0
    # Title is the provider's display title.
    title: str = ''
    # Overview is the movie summary text.
    overview: str = ''
    # ReleaseDate is the movie release date.
    release_date: str = ''


setattr(Movie, '__module__', 'dex_connectors.tmdb.models')


# MoviePage is one search results page.
@dataclass(frozen=True, slots=True)
class MoviePage:
    # Page is the one-based movie search page.
    page: int = 0
    # TotalPages is the number of matching search pages.
    total_pages: int = 0
    # TotalResults is the number of matching movies.
    total_results: int = 0
    # Results contains one movie search page.
    results: tuple[Movie, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'results', _replace_nil_slices(self.results, 1))


MoviePage.__annotations__['results'] = tuple[Movie, ...] | None
MoviePage.__dataclass_fields__['results'].type = tuple[Movie, ...] | None
setattr(MoviePage, '__module__', 'dex_connectors.tmdb.models')


# GetMovieInput identifies a movie by TMDB ID.
@dataclass(frozen=True, slots=True)
class GetMovieInput:
    # ID is the provider's stable resource identifier.
    id: int = 0


setattr(GetMovieInput, '__module__', 'dex_connectors.tmdb.models')


# SearchTVInput searches TV series by title.
@dataclass(frozen=True, slots=True)
class SearchTVInput:
    # Query is the title search expression.
    query: str = ''
    # Page is the one-based results page; zero uses the provider default.
    page: int = 0


setattr(SearchTVInput, '__module__', 'dex_connectors.tmdb.models')


# TVSeries contains selected public TV series fields.
@dataclass(frozen=True, slots=True)
class TVSeries:
    # ID is the provider's stable series identifier.
    id: int = 0
    # Name is the series display name.
    name: str = ''
    # Overview is the series summary.
    overview: str = ''
    # FirstAirDate is the first broadcast date.
    first_air_date: str = ''


setattr(TVSeries, '__module__', 'dex_connectors.tmdb.models')


# TVPage is one TV search results page.
@dataclass(frozen=True, slots=True)
class TVPage:
    # Page is the one-based results page.
    page: int = 0
    # TotalPages is the number of matching pages.
    total_pages: int = 0
    # TotalResults is the number of matching series.
    total_results: int = 0
    # Results contains series on this page.
    results: tuple[TVSeries, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'results', _replace_nil_slices(self.results, 1))


TVPage.__annotations__['results'] = tuple[TVSeries, ...] | None
TVPage.__dataclass_fields__['results'].type = tuple[TVSeries, ...] | None
setattr(TVPage, '__module__', 'dex_connectors.tmdb.models')


# GetTVInput identifies a TV series by TMDB ID.
@dataclass(frozen=True, slots=True)
class GetTVInput:
    # ID is the provider's stable series identifier.
    id: int = 0


setattr(GetTVInput, '__module__', 'dex_connectors.tmdb.models')


# SearchPeopleInput searches people by name.
@dataclass(frozen=True, slots=True)
class SearchPeopleInput:
    # Query is the name search expression.
    query: str = ''
    # Page is the one-based results page; zero uses the provider default.
    page: int = 0


setattr(SearchPeopleInput, '__module__', 'dex_connectors.tmdb.models')


# Person contains selected public person fields.
@dataclass(frozen=True, slots=True)
class Person:
    # ID is the provider's stable person identifier.
    id: int = 0
    # Name is the person's display name.
    name: str = ''
    # KnownForDepartment describes the person's primary work.
    known_for_department: str = ''
    # Biography is the person's public biography when available.
    biography: str = ''


setattr(Person, '__module__', 'dex_connectors.tmdb.models')


# PeoplePage is one person search results page.
@dataclass(frozen=True, slots=True)
class PeoplePage:
    # Page is the one-based results page.
    page: int = 0
    # TotalPages is the number of matching pages.
    total_pages: int = 0
    # TotalResults is the number of matching people.
    total_results: int = 0
    # Results contains people on this page.
    results: tuple[Person, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'results', _replace_nil_slices(self.results, 1))


PeoplePage.__annotations__['results'] = tuple[Person, ...] | None
PeoplePage.__dataclass_fields__['results'].type = tuple[Person, ...] | None
setattr(PeoplePage, '__module__', 'dex_connectors.tmdb.models')


# GetPersonInput identifies a person by TMDB ID.
@dataclass(frozen=True, slots=True)
class GetPersonInput:
    # ID is the provider's stable person identifier.
    id: int = 0


setattr(GetPersonInput, '__module__', 'dex_connectors.tmdb.models')
