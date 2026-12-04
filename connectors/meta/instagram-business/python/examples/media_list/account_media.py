# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read an Instagram account and inspect the first media object on its first page."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.meta_instagram_business import (
    Connection,
    GetAccountInput,
    GetMediaInput,
    InstagramAccount,
    InstagramMedia,
    ListMediaInput,
    MediaListPage,
    new_get_account_step,
    new_get_media_step,
    new_list_media_step,
)

CONNECTION_NAME = "instagram-business"
_ACCOUNT = dex.Attribute("instagram-first-media-account", InstagramAccount)


@dataclass(frozen=True, slots=True)
class AccountRequest:
    """Numeric professional account ID linked to a Facebook Page."""

    ig_user_id: str = field(metadata={"dex_json_name": "igUserId"})


@dataclass(frozen=True, slots=True)
class AccountMedia:
    """Public profile and first media detail, absent when the first page has no media."""

    account: InstagramAccount
    media: InstagramMedia | None = None


# dex:group group-id:instagram group-label:"Instagram Business"
# dex:explanation text:"Look up the requested professional account."
class _StartAccount(dex.Step[AccountRequest]):
    def get_step_type(self) -> str:
        return "StartInstagramAccount"

    def execute(self, context: dex.Context, input: AccountRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("GetInstagramAccount"), GetAccountInput(input.ig_user_id))


# dex:group group-id:instagram group-label:"Instagram Business"
# dex:explanation text:"Save the returned account and request its first media page."
class _ListAccountMedia(dex.Step[QueryResult[InstagramAccount]]):
    def get_step_type(self) -> str:
        return "ListInstagramAccountMedia"

    def execute(self, context: dex.Context, input: QueryResult[InstagramAccount]) -> dex.StepDecision:
        _ACCOUNT.set(context, input.value)
        return dex.go_to(dex.StepRef("ReadInstagramMediaPage"), ListMediaInput(ig_user_id=input.value.id))


# dex:group group-id:instagram group-label:"Instagram Business"
# dex:explanation text:"Read the first listed media object, or return the account alone for an empty page."
class _SelectMedia(dex.Step[QueryResult[MediaListPage]]):
    def get_step_type(self) -> str:
        return "SelectInstagramMedia"

    def execute(self, context: dex.Context, input: QueryResult[MediaListPage]) -> dex.StepDecision:
        if not input.value.media:
            return dex.graceful_complete(AccountMedia(_ACCOUNT.get(context)))
        return dex.go_to(dex.StepRef("GetInstagramMedia"), GetMediaInput(input.value.media[0].id))


# dex:group group-id:instagram group-label:"Instagram Business"
# dex:explanation text:"Return the account with the selected media detail."
class _ReturnAccountMedia(dex.Step[QueryResult[InstagramMedia]]):
    def get_step_type(self) -> str:
        return "ReturnInstagramAccountMedia"

    def execute(self, context: dex.Context, input: QueryResult[InstagramMedia]) -> dex.StepDecision:
        return dex.graceful_complete(AccountMedia(_ACCOUNT.get(context), input.value))


class AccountMediaFlow(dex.Flow[AccountRequest]):
    """Inspect an Instagram account and the first media object on its first page."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartAccount()
        self.list_account_media = _ListAccountMedia()
        self.select = _SelectMedia()
        self.complete = _ReturnAccountMedia()
        self.account = new_get_account_step(
            step_type="GetInstagramAccount",
            step_input_type=GetAccountInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.list_account_media,
            annotations={
                "groupId": "instagram",
                "groupLabel": "Instagram Business",
                "explanation": "Read the public professional profile.",
            },
        )
        self.page = new_list_media_step(
            step_type="ReadInstagramMediaPage",
            step_input_type=ListMediaInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "instagram",
                "groupLabel": "Instagram Business",
                "explanation": "List the first page of media for the returned account.",
            },
        )
        self.detail = new_get_media_step(
            step_type="GetInstagramMedia",
            step_input_type=GetMediaInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "instagram",
                "groupLabel": "Instagram Business",
                "explanation": "Read public metadata for the first media ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "InstagramBusinessAccountMediaPython"

    def get_steps(self) -> dex.StepList[AccountRequest]:
        return dex.StepList.start_step(self.start).other_steps(
            self.account, self.list_account_media, self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of(_ACCOUNT)
