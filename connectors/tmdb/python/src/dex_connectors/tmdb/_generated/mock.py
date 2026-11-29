# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import GetMovieInput, GetPersonInput, GetTVInput, Movie, MoviePage, PeoplePage, Person, SearchMoviesInput, SearchPeopleInput, SearchTVInput, TVPage, TVSeries
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_MOVIE_DEFINITION, GET_PERSON_DEFINITION, GET_TV_DEFINITION, INVALID_RESPONSE, NOT_FOUND, PROVIDER_REJECTED, SEARCHED, SEARCH_MOVIES_DEFINITION, SEARCH_PEOPLE_DEFINITION, SEARCH_TV_DEFINITION

def search_movies_searched(value: MoviePage, failure: Failure | None = None) -> Case[MoviePage]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_movies_searched, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_movies_provider_rejected(value: MoviePage, failure: Failure | None = None) -> Case[MoviePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_movies_provider_rejected, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_movies_invalid_response(value: MoviePage, failure: Failure | None = None) -> Case[MoviePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_movies_invalid_response, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_movies_defect(value: MoviePage, failure: Failure | None = None) -> Case[MoviePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_movies_defect, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_movies_retry(failure: Failure, after_seconds: float = 0) -> Case[MoviePage]:
    return Case.retry(failure, after_seconds)

setattr(search_movies_retry, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_movies_default() -> Case[MoviePage]:
    return Case.branch_result(SEARCHED, MoviePage(page=1, total_pages=1, total_results=1, results=(Movie(id=343611, title='Jack Reacher: Never Go Back', overview='A thriller.', release_date='2016-10-19'),)))

setattr(search_movies_default, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_movie_found(value: Movie, failure: Failure | None = None) -> Case[Movie]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_movie_found, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_movie_not_found(value: Movie, failure: Failure | None = None) -> Case[Movie]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_movie_not_found, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_movie_provider_rejected(value: Movie, failure: Failure | None = None) -> Case[Movie]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_movie_provider_rejected, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_movie_invalid_response(value: Movie, failure: Failure | None = None) -> Case[Movie]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_movie_invalid_response, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_movie_defect(value: Movie, failure: Failure | None = None) -> Case[Movie]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_movie_defect, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_movie_retry(failure: Failure, after_seconds: float = 0) -> Case[Movie]:
    return Case.retry(failure, after_seconds)

setattr(get_movie_retry, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_movie_default() -> Case[Movie]:
    return Case.branch_result(FOUND, Movie(id=343611, title='Jack Reacher: Never Go Back', overview='A thriller.', release_date='2016-10-19'))

setattr(get_movie_default, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_tv_searched(value: TVPage, failure: Failure | None = None) -> Case[TVPage]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_tv_searched, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_tv_provider_rejected(value: TVPage, failure: Failure | None = None) -> Case[TVPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_tv_provider_rejected, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_tv_invalid_response(value: TVPage, failure: Failure | None = None) -> Case[TVPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_tv_invalid_response, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_tv_defect(value: TVPage, failure: Failure | None = None) -> Case[TVPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_tv_defect, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_tv_retry(failure: Failure, after_seconds: float = 0) -> Case[TVPage]:
    return Case.retry(failure, after_seconds)

setattr(search_tv_retry, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_tv_default() -> Case[TVPage]:
    return Case.branch_result(SEARCHED, TVPage(page=1, total_pages=1, total_results=1, results=(TVSeries(id=1396, name='Breaking Bad', overview='A chemistry teacher enters the drug trade.', first_air_date='2008-01-20'),)))

setattr(search_tv_default, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_tv_found(value: TVSeries, failure: Failure | None = None) -> Case[TVSeries]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_tv_found, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_tv_not_found(value: TVSeries, failure: Failure | None = None) -> Case[TVSeries]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_tv_not_found, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_tv_provider_rejected(value: TVSeries, failure: Failure | None = None) -> Case[TVSeries]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_tv_provider_rejected, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_tv_invalid_response(value: TVSeries, failure: Failure | None = None) -> Case[TVSeries]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_tv_invalid_response, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_tv_defect(value: TVSeries, failure: Failure | None = None) -> Case[TVSeries]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_tv_defect, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_tv_retry(failure: Failure, after_seconds: float = 0) -> Case[TVSeries]:
    return Case.retry(failure, after_seconds)

setattr(get_tv_retry, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_tv_default() -> Case[TVSeries]:
    return Case.branch_result(FOUND, TVSeries(id=1396, name='Breaking Bad', overview='A chemistry teacher enters the drug trade.', first_air_date='2008-01-20'))

setattr(get_tv_default, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_people_searched(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_people_searched, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_people_provider_rejected(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_people_provider_rejected, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_people_invalid_response(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_people_invalid_response, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_people_defect(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_people_defect, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_people_retry(failure: Failure, after_seconds: float = 0) -> Case[PeoplePage]:
    return Case.retry(failure, after_seconds)

setattr(search_people_retry, '__module__', "dex_connectors.tmdb.tmdbmock")

def search_people_default() -> Case[PeoplePage]:
    return Case.branch_result(SEARCHED, PeoplePage(page=1, total_pages=1, total_results=1, results=(Person(id=287, name='Brad Pitt', known_for_department='Acting'),)))

setattr(search_people_default, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_person_found(value: Person, failure: Failure | None = None) -> Case[Person]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_person_found, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_person_not_found(value: Person, failure: Failure | None = None) -> Case[Person]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_person_not_found, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_person_provider_rejected(value: Person, failure: Failure | None = None) -> Case[Person]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_person_provider_rejected, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_person_invalid_response(value: Person, failure: Failure | None = None) -> Case[Person]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_person_invalid_response, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_person_defect(value: Person, failure: Failure | None = None) -> Case[Person]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_person_defect, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_person_retry(failure: Failure, after_seconds: float = 0) -> Case[Person]:
    return Case.retry(failure, after_seconds)

setattr(get_person_retry, '__module__', "dex_connectors.tmdb.tmdbmock")

def get_person_default() -> Case[Person]:
    return Case.branch_result(FOUND, Person(id=287, name='Brad Pitt', known_for_department='Acting', biography='A film actor.'))

setattr(get_person_default, '__module__', "dex_connectors.tmdb.tmdbmock")


class Mock:

    def __init__(self, connection_name: str = "tmdb") -> None:
        self.search_movies_script: Query[SearchMoviesInput, MoviePage] = Query(SEARCH_MOVIES_DEFINITION)
        self.search_movies_script.default(search_movies_default())
        self.get_movie_script: Query[GetMovieInput, Movie] = Query(GET_MOVIE_DEFINITION)
        self.get_movie_script.default(get_movie_default())
        self.search_tv_script: Query[SearchTVInput, TVPage] = Query(SEARCH_TV_DEFINITION)
        self.search_tv_script.default(search_tv_default())
        self.get_tv_script: Query[GetTVInput, TVSeries] = Query(GET_TV_DEFINITION)
        self.get_tv_script.default(get_tv_default())
        self.search_people_script: Query[SearchPeopleInput, PeoplePage] = Query(SEARCH_PEOPLE_DEFINITION)
        self.search_people_script.default(search_people_default())
        self.get_person_script: Query[GetPersonInput, Person] = Query(GET_PERSON_DEFINITION)
        self.get_person_script.default(get_person_default())
        self._connection = new_connection_with_operations(
            search_movies=self.search_movies_script,
            get_movie=self.get_movie_script,
            search_tv=self.search_tv_script,
            get_tv=self.get_tv_script,
            search_people=self.search_people_script,
            get_person=self.get_person_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.tmdb.tmdbmock")

__all__ = [
    "Mock",
    "search_movies_searched",
    "search_movies_provider_rejected",
    "search_movies_invalid_response",
    "search_movies_defect",
    "search_movies_retry",
    "search_movies_default",
    "get_movie_found",
    "get_movie_not_found",
    "get_movie_provider_rejected",
    "get_movie_invalid_response",
    "get_movie_defect",
    "get_movie_retry",
    "get_movie_default",
    "search_tv_searched",
    "search_tv_provider_rejected",
    "search_tv_invalid_response",
    "search_tv_defect",
    "search_tv_retry",
    "search_tv_default",
    "get_tv_found",
    "get_tv_not_found",
    "get_tv_provider_rejected",
    "get_tv_invalid_response",
    "get_tv_defect",
    "get_tv_retry",
    "get_tv_default",
    "search_people_searched",
    "search_people_provider_rejected",
    "search_people_invalid_response",
    "search_people_defect",
    "search_people_retry",
    "search_people_default",
    "get_person_found",
    "get_person_not_found",
    "get_person_provider_rejected",
    "get_person_invalid_response",
    "get_person_defect",
    "get_person_retry",
    "get_person_default",
]
