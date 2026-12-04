# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import GetAccountInput, GetMediaInput, InstagramAccount, InstagramMedia, ListMediaInput, MediaListPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_ACCOUNT_DEFINITION, GET_MEDIA_DEFINITION, INVALID_RESPONSE, LISTED, LIST_MEDIA_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def get_account_found(value: InstagramAccount, failure: Failure | None = None) -> Case[InstagramAccount]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_account_found, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def get_account_not_found(value: InstagramAccount, failure: Failure | None = None) -> Case[InstagramAccount]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_account_not_found, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def get_account_provider_rejected(value: InstagramAccount, failure: Failure | None = None) -> Case[InstagramAccount]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_account_provider_rejected, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def get_account_invalid_response(value: InstagramAccount, failure: Failure | None = None) -> Case[InstagramAccount]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_account_invalid_response, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def get_account_defect(value: InstagramAccount, failure: Failure | None = None) -> Case[InstagramAccount]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_account_defect, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def get_account_retry(failure: Failure, after_seconds: float = 0) -> Case[InstagramAccount]:
    return Case.retry(failure, after_seconds)

setattr(get_account_retry, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def get_account_found_default() -> Case[InstagramAccount]:
    return Case.branch_result(FOUND, InstagramAccount(id='17800000000000001', username='example_business', media_count=1))

setattr(get_account_found_default, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def get_media_found(value: InstagramMedia, failure: Failure | None = None) -> Case[InstagramMedia]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_media_found, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def get_media_not_found(value: InstagramMedia, failure: Failure | None = None) -> Case[InstagramMedia]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_media_not_found, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def get_media_provider_rejected(value: InstagramMedia, failure: Failure | None = None) -> Case[InstagramMedia]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_media_provider_rejected, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def get_media_invalid_response(value: InstagramMedia, failure: Failure | None = None) -> Case[InstagramMedia]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_media_invalid_response, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def get_media_defect(value: InstagramMedia, failure: Failure | None = None) -> Case[InstagramMedia]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_media_defect, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def get_media_retry(failure: Failure, after_seconds: float = 0) -> Case[InstagramMedia]:
    return Case.retry(failure, after_seconds)

setattr(get_media_retry, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def get_media_found_default() -> Case[InstagramMedia]:
    return Case.branch_result(FOUND, InstagramMedia(id='17900000000000001', caption='Hello', timestamp='2026-11-08T10:00:00+0000', permalink='https://www.instagram.com/p/example/', media_type='IMAGE'))

setattr(get_media_found_default, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def list_media_listed(value: MediaListPage, failure: Failure | None = None) -> Case[MediaListPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_media_listed, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def list_media_not_found(value: MediaListPage, failure: Failure | None = None) -> Case[MediaListPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_media_not_found, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def list_media_provider_rejected(value: MediaListPage, failure: Failure | None = None) -> Case[MediaListPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_media_provider_rejected, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def list_media_invalid_response(value: MediaListPage, failure: Failure | None = None) -> Case[MediaListPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_media_invalid_response, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def list_media_defect(value: MediaListPage, failure: Failure | None = None) -> Case[MediaListPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_media_defect, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def list_media_retry(failure: Failure, after_seconds: float = 0) -> Case[MediaListPage]:
    return Case.retry(failure, after_seconds)

setattr(list_media_retry, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

def list_media_listed_default() -> Case[MediaListPage]:
    return Case.branch_result(LISTED, MediaListPage(media=(InstagramMedia(id='17900000000000001', caption='Hello', timestamp='2026-11-08T10:00:00+0000', permalink='https://www.instagram.com/p/example/', media_type='IMAGE'),), next_cursor=''))

setattr(list_media_listed_default, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")


class Mock:

    def __init__(self, connection_name: str = "instagram-business") -> None:
        self.get_account_script: Query[GetAccountInput, InstagramAccount] = Query(GET_ACCOUNT_DEFINITION)
        self.get_account_script.default(get_account_found_default())
        self.get_media_script: Query[GetMediaInput, InstagramMedia] = Query(GET_MEDIA_DEFINITION)
        self.get_media_script.default(get_media_found_default())
        self.list_media_script: Query[ListMediaInput, MediaListPage] = Query(LIST_MEDIA_DEFINITION)
        self.list_media_script.default(list_media_listed_default())
        self._connection = new_connection_with_operations(
            get_account=self.get_account_script,
            get_media=self.get_media_script,
            list_media=self.list_media_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.meta_instagram_business.instagrambusinessmock")

__all__ = [
    "Mock",
    "get_account_found",
    "get_account_not_found",
    "get_account_provider_rejected",
    "get_account_invalid_response",
    "get_account_defect",
    "get_account_retry",
    "get_account_found_default",
    "get_media_found",
    "get_media_not_found",
    "get_media_provider_rejected",
    "get_media_invalid_response",
    "get_media_defect",
    "get_media_retry",
    "get_media_found_default",
    "list_media_listed",
    "list_media_not_found",
    "list_media_provider_rejected",
    "list_media_invalid_response",
    "list_media_defect",
    "list_media_retry",
    "list_media_listed_default",
]
