# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public manifest-backed mock helpers."""

from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Failure as Failure
from dex_connectors.sdk.connectormock import Case as Case
from dex_connectors.sdk.connectormock import Query as Query

from .._generated.mock import Mock as Mock
from .._generated.mock import get_movie_default as get_movie_default
from .._generated.mock import get_movie_found as get_movie_found
from .._generated.mock import get_movie_not_found as get_movie_not_found
from .._generated.mock import (
    get_person_default as get_person_default,
)
from .._generated.mock import (
    get_person_defect as get_person_defect,
)
from .._generated.mock import (
    get_person_found as get_person_found,
)
from .._generated.mock import (
    get_person_invalid_response as get_person_invalid_response,
)
from .._generated.mock import (
    get_person_not_found as get_person_not_found,
)
from .._generated.mock import (
    get_person_provider_rejected as get_person_provider_rejected,
)
from .._generated.mock import (
    get_person_retry as get_person_retry,
)
from .._generated.mock import (
    get_tv_default as get_tv_default,
)
from .._generated.mock import (
    get_tv_defect as get_tv_defect,
)
from .._generated.mock import (
    get_tv_found as get_tv_found,
)
from .._generated.mock import (
    get_tv_invalid_response as get_tv_invalid_response,
)
from .._generated.mock import (
    get_tv_not_found as get_tv_not_found,
)
from .._generated.mock import (
    get_tv_provider_rejected as get_tv_provider_rejected,
)
from .._generated.mock import (
    get_tv_retry as get_tv_retry,
)
from .._generated.mock import search_movies_default as search_movies_default
from .._generated.mock import search_movies_provider_rejected as search_movies_provider_rejected
from .._generated.mock import search_movies_searched as search_movies_searched
from .._generated.mock import (
    search_people_default as search_people_default,
)
from .._generated.mock import (
    search_people_defect as search_people_defect,
)
from .._generated.mock import (
    search_people_invalid_response as search_people_invalid_response,
)
from .._generated.mock import (
    search_people_provider_rejected as search_people_provider_rejected,
)
from .._generated.mock import (
    search_people_retry as search_people_retry,
)
from .._generated.mock import (
    search_people_searched as search_people_searched,
)
from .._generated.mock import (
    search_tv_default as search_tv_default,
)
from .._generated.mock import (
    search_tv_defect as search_tv_defect,
)
from .._generated.mock import (
    search_tv_invalid_response as search_tv_invalid_response,
)
from .._generated.mock import (
    search_tv_provider_rejected as search_tv_provider_rejected,
)
from .._generated.mock import (
    search_tv_retry as search_tv_retry,
)
from .._generated.mock import (
    search_tv_searched as search_tv_searched,
)
from ..client import CONNECTOR_ID as CONNECTOR_ID
from ..client import FOUND as FOUND
from ..client import GET_MOVIE_DEFINITION as GET_MOVIE_DEFINITION
from ..client import NOT_FOUND as NOT_FOUND
from ..client import PROVIDER_REJECTED as PROVIDER_REJECTED
from ..client import SEARCH_MOVIES_DEFINITION as SEARCH_MOVIES_DEFINITION
from ..client import SEARCHED as SEARCHED
from ..connection import Connection as Connection
from ..connection import new_connection_with_operations as new_connection_with_operations
from ..models import GetMovieInput as GetMovieInput
from ..models import Movie as Movie
from ..models import MoviePage as MoviePage
from ..models import SearchMoviesInput as SearchMoviesInput

__all__ = [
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
    "Mock",
    "search_movies_searched",
    "search_movies_provider_rejected",
    "search_movies_default",
    "get_movie_found",
    "get_movie_not_found",
    "get_movie_default",
]

Mock.__doc__ = "Script TMDB operations, defaulting to their manifest answers."

search_movies_searched.__doc__ = "Script the successful searched route."
search_movies_provider_rejected.__doc__ = "Script a definite provider rejection of the search."
search_movies_default.__doc__ = "Return the manifest's searchMoviesDefault answer."
get_movie_found.__doc__ = "Script the successful found route."
get_movie_not_found.__doc__ = "Script a missing movie."
get_movie_default.__doc__ = "Return the manifest's getMovieDefault answer."
