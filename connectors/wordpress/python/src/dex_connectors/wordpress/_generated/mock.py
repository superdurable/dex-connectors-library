# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreatePageInput, CreatePostInput, CreatedPost, DeletePageInput, DeletePostInput, GetPageInput, GetPostInput, GetUserInput, ListPagesInput, ListPostsInput, ListUsersInput, Page, PagePage, Post, PostPage, RenderedText, UpdatePageInput, UpdatePostInput, UpdateUserInput, User, UserPage
from .definitions import CONNECTOR_ID, CREATED, CREATE_PAGE_DEFINITION, CREATE_POST_DEFINITION, DEFECT, DELETED, DELETE_PAGE_DEFINITION, DELETE_POST_DEFINITION, FOUND, GET_PAGE_DEFINITION, GET_POST_DEFINITION, GET_USER_DEFINITION, INVALID_RESPONSE, LISTED, LIST_PAGES_DEFINITION, LIST_POSTS_DEFINITION, LIST_USERS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_PAGE_DEFINITION, UPDATE_POST_DEFINITION, UPDATE_USER_DEFINITION

def create_post_created(value: CreatedPost, failure: Failure | None = None) -> Case[CreatedPost]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_post_created, '__module__', "dex_connectors.wordpress.wordpressmock")

def create_post_provider_rejected(value: CreatedPost, failure: Failure | None = None) -> Case[CreatedPost]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_post_provider_rejected, '__module__', "dex_connectors.wordpress.wordpressmock")

def create_post_uncertain(value: CreatedPost, failure: Failure) -> Case[CreatedPost]:
    return Case.uncertain(value, failure)

setattr(create_post_uncertain, '__module__', "dex_connectors.wordpress.wordpressmock")

def create_post_defect(value: CreatedPost, failure: Failure | None = None) -> Case[CreatedPost]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_post_defect, '__module__', "dex_connectors.wordpress.wordpressmock")

def create_post_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedPost]:
    return Case.retry(failure, after_seconds)

setattr(create_post_retry, '__module__', "dex_connectors.wordpress.wordpressmock")

def create_post_created_draft() -> Case[CreatedPost]:
    return Case.branch_result(CREATED, CreatedPost(id=43, status='draft'))

setattr(create_post_created_draft, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_post_found(value: Post, failure: Failure | None = None) -> Case[Post]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_post_found, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_post_not_found(value: Post, failure: Failure | None = None) -> Case[Post]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_post_not_found, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_post_provider_rejected(value: Post, failure: Failure | None = None) -> Case[Post]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_post_provider_rejected, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_post_invalid_response(value: Post, failure: Failure | None = None) -> Case[Post]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_post_invalid_response, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_post_defect(value: Post, failure: Failure | None = None) -> Case[Post]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_post_defect, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_post_retry(failure: Failure, after_seconds: float = 0) -> Case[Post]:
    return Case.retry(failure, after_seconds)

setattr(get_post_retry, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_post_published_post() -> Case[Post]:
    return Case.branch_result(FOUND, Post(id=42, slug='meridian-release', status='publish', link='https://example.test/meridian-release/', title=RenderedText(rendered='Meridian release'), content=RenderedText(rendered='<p>Released.</p>'), date_gmt='2026-11-07T12:00:00'))

setattr(get_post_published_post, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_posts_listed(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_posts_listed, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_posts_provider_rejected(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_posts_provider_rejected, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_posts_invalid_response(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_posts_invalid_response, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_posts_defect(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_posts_defect, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_posts_retry(failure: Failure, after_seconds: float = 0) -> Case[PostPage]:
    return Case.retry(failure, after_seconds)

setattr(list_posts_retry, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_posts_published_posts() -> Case[PostPage]:
    return Case.branch_result(LISTED, PostPage(posts=(Post(id=42, slug='meridian-release', status='publish', link='https://example.test/meridian-release/', title=RenderedText(rendered='Meridian release'), content=RenderedText(rendered='<p>Released.</p>'), date_gmt='2026-11-07T12:00:00'),), page=1, total=1, total_pages=1))

setattr(list_posts_published_posts, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_post_updated(value: CreatedPost, failure: Failure | None = None) -> Case[CreatedPost]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_post_updated, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_post_not_found(value: CreatedPost, failure: Failure | None = None) -> Case[CreatedPost]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_post_not_found, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_post_provider_rejected(value: CreatedPost, failure: Failure | None = None) -> Case[CreatedPost]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_post_provider_rejected, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_post_invalid_response(value: CreatedPost, failure: Failure | None = None) -> Case[CreatedPost]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_post_invalid_response, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_post_defect(value: CreatedPost, failure: Failure | None = None) -> Case[CreatedPost]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_post_defect, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_post_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedPost]:
    return Case.retry(failure, after_seconds)

setattr(update_post_retry, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_post_default_answer() -> Case[CreatedPost]:
    return Case.branch_result(UPDATED, CreatedPost(id=42, status='publish'))

setattr(update_post_default_answer, '__module__', "dex_connectors.wordpress.wordpressmock")

def delete_post_deleted(value: CreatedPost, failure: Failure | None = None) -> Case[CreatedPost]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_post_deleted, '__module__', "dex_connectors.wordpress.wordpressmock")

def delete_post_not_found(value: CreatedPost, failure: Failure | None = None) -> Case[CreatedPost]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_post_not_found, '__module__', "dex_connectors.wordpress.wordpressmock")

def delete_post_provider_rejected(value: CreatedPost, failure: Failure | None = None) -> Case[CreatedPost]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_post_provider_rejected, '__module__', "dex_connectors.wordpress.wordpressmock")

def delete_post_invalid_response(value: CreatedPost, failure: Failure | None = None) -> Case[CreatedPost]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_post_invalid_response, '__module__', "dex_connectors.wordpress.wordpressmock")

def delete_post_defect(value: CreatedPost, failure: Failure | None = None) -> Case[CreatedPost]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_post_defect, '__module__', "dex_connectors.wordpress.wordpressmock")

def delete_post_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedPost]:
    return Case.retry(failure, after_seconds)

setattr(delete_post_retry, '__module__', "dex_connectors.wordpress.wordpressmock")

def delete_post_default_answer() -> Case[CreatedPost]:
    return Case.branch_result(DELETED, CreatedPost(id=42, status='trash'))

setattr(delete_post_default_answer, '__module__', "dex_connectors.wordpress.wordpressmock")

def create_page_created(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_page_created, '__module__', "dex_connectors.wordpress.wordpressmock")

def create_page_not_found(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(create_page_not_found, '__module__', "dex_connectors.wordpress.wordpressmock")

def create_page_provider_rejected(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_page_provider_rejected, '__module__', "dex_connectors.wordpress.wordpressmock")

def create_page_invalid_response(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_page_invalid_response, '__module__', "dex_connectors.wordpress.wordpressmock")

def create_page_uncertain(value: Page, failure: Failure) -> Case[Page]:
    return Case.uncertain(value, failure)

setattr(create_page_uncertain, '__module__', "dex_connectors.wordpress.wordpressmock")

def create_page_defect(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_page_defect, '__module__', "dex_connectors.wordpress.wordpressmock")

def create_page_retry(failure: Failure, after_seconds: float = 0) -> Case[Page]:
    return Case.retry(failure, after_seconds)

setattr(create_page_retry, '__module__', "dex_connectors.wordpress.wordpressmock")

def create_page_default_answer() -> Case[Page]:
    return Case.branch_result(CREATED, Page(id=51, slug='sample-page', status='draft', link='https://example.test/sample-page/', title=RenderedText(rendered='Sample page')))

setattr(create_page_default_answer, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_page_found(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_page_found, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_page_not_found(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_page_not_found, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_page_provider_rejected(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_page_provider_rejected, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_page_invalid_response(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_page_invalid_response, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_page_defect(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_page_defect, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_page_retry(failure: Failure, after_seconds: float = 0) -> Case[Page]:
    return Case.retry(failure, after_seconds)

setattr(get_page_retry, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_page_default_answer() -> Case[Page]:
    return Case.branch_result(FOUND, Page(id=51, slug='sample-page', status='publish', link='https://example.test/sample-page/', title=RenderedText(rendered='Sample page')))

setattr(get_page_default_answer, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_pages_listed(value: PagePage, failure: Failure | None = None) -> Case[PagePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_pages_listed, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_pages_not_found(value: PagePage, failure: Failure | None = None) -> Case[PagePage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_pages_not_found, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_pages_provider_rejected(value: PagePage, failure: Failure | None = None) -> Case[PagePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_pages_provider_rejected, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_pages_invalid_response(value: PagePage, failure: Failure | None = None) -> Case[PagePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_pages_invalid_response, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_pages_defect(value: PagePage, failure: Failure | None = None) -> Case[PagePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_pages_defect, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_pages_retry(failure: Failure, after_seconds: float = 0) -> Case[PagePage]:
    return Case.retry(failure, after_seconds)

setattr(list_pages_retry, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_pages_default_answer() -> Case[PagePage]:
    return Case.branch_result(LISTED, PagePage(pages=(Page(id=51, slug='sample-page', status='publish', link='https://example.test/sample-page/', title=RenderedText(rendered='Sample page')),)))

setattr(list_pages_default_answer, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_page_updated(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_page_updated, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_page_not_found(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_page_not_found, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_page_provider_rejected(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_page_provider_rejected, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_page_invalid_response(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_page_invalid_response, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_page_defect(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_page_defect, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_page_retry(failure: Failure, after_seconds: float = 0) -> Case[Page]:
    return Case.retry(failure, after_seconds)

setattr(update_page_retry, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_page_default_answer() -> Case[Page]:
    return Case.branch_result(UPDATED, Page(id=51, slug='sample-page', status='publish', link='https://example.test/sample-page/', title=RenderedText(rendered='Sample page')))

setattr(update_page_default_answer, '__module__', "dex_connectors.wordpress.wordpressmock")

def delete_page_deleted(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_page_deleted, '__module__', "dex_connectors.wordpress.wordpressmock")

def delete_page_not_found(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_page_not_found, '__module__', "dex_connectors.wordpress.wordpressmock")

def delete_page_provider_rejected(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_page_provider_rejected, '__module__', "dex_connectors.wordpress.wordpressmock")

def delete_page_invalid_response(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_page_invalid_response, '__module__', "dex_connectors.wordpress.wordpressmock")

def delete_page_defect(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_page_defect, '__module__', "dex_connectors.wordpress.wordpressmock")

def delete_page_retry(failure: Failure, after_seconds: float = 0) -> Case[Page]:
    return Case.retry(failure, after_seconds)

setattr(delete_page_retry, '__module__', "dex_connectors.wordpress.wordpressmock")

def delete_page_default_answer() -> Case[Page]:
    return Case.branch_result(DELETED, Page(id=51, slug='sample-page', status='trash', link='https://example.test/sample-page/', title=RenderedText(rendered='Sample page')))

setattr(delete_page_default_answer, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_user_found(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_user_found, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_user_not_found(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_user_not_found, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_user_provider_rejected(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_user_provider_rejected, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_user_invalid_response(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_user_invalid_response, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_user_defect(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_user_defect, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_user_retry(failure: Failure, after_seconds: float = 0) -> Case[User]:
    return Case.retry(failure, after_seconds)

setattr(get_user_retry, '__module__', "dex_connectors.wordpress.wordpressmock")

def get_user_default_answer() -> Case[User]:
    return Case.branch_result(FOUND, User(id=7, name='Sample Editor', slug='sample-editor'))

setattr(get_user_default_answer, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_users_listed(value: UserPage, failure: Failure | None = None) -> Case[UserPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_users_listed, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_users_not_found(value: UserPage, failure: Failure | None = None) -> Case[UserPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_users_not_found, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_users_provider_rejected(value: UserPage, failure: Failure | None = None) -> Case[UserPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_users_provider_rejected, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_users_invalid_response(value: UserPage, failure: Failure | None = None) -> Case[UserPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_users_invalid_response, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_users_defect(value: UserPage, failure: Failure | None = None) -> Case[UserPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_users_defect, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_users_retry(failure: Failure, after_seconds: float = 0) -> Case[UserPage]:
    return Case.retry(failure, after_seconds)

setattr(list_users_retry, '__module__', "dex_connectors.wordpress.wordpressmock")

def list_users_default_answer() -> Case[UserPage]:
    return Case.branch_result(LISTED, UserPage(users=(User(id=7, name='Sample Editor', slug='sample-editor'),)))

setattr(list_users_default_answer, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_user_updated(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_user_updated, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_user_not_found(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_user_not_found, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_user_provider_rejected(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_user_provider_rejected, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_user_invalid_response(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_user_invalid_response, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_user_defect(value: User, failure: Failure | None = None) -> Case[User]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_user_defect, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_user_retry(failure: Failure, after_seconds: float = 0) -> Case[User]:
    return Case.retry(failure, after_seconds)

setattr(update_user_retry, '__module__', "dex_connectors.wordpress.wordpressmock")

def update_user_default_answer() -> Case[User]:
    return Case.branch_result(UPDATED, User(id=7, name='Sample Editor', slug='sample-editor'))

setattr(update_user_default_answer, '__module__', "dex_connectors.wordpress.wordpressmock")


class Mock:

    def __init__(self, connection_name: str = "wordpress") -> None:
        self.create_post_script: Mutation[CreatePostInput, CreatedPost] = Mutation(CREATE_POST_DEFINITION)
        self.create_post_script.default(create_post_created_draft())
        self.get_post_script: Query[GetPostInput, Post] = Query(GET_POST_DEFINITION)
        self.get_post_script.default(get_post_published_post())
        self.list_posts_script: Query[ListPostsInput, PostPage] = Query(LIST_POSTS_DEFINITION)
        self.list_posts_script.default(list_posts_published_posts())
        self.update_post_script: Mutation[UpdatePostInput, CreatedPost] = Mutation(UPDATE_POST_DEFINITION)
        self.update_post_script.default(update_post_default_answer())
        self.delete_post_script: Mutation[DeletePostInput, CreatedPost] = Mutation(DELETE_POST_DEFINITION)
        self.delete_post_script.default(delete_post_default_answer())
        self.create_page_script: Mutation[CreatePageInput, Page] = Mutation(CREATE_PAGE_DEFINITION)
        self.create_page_script.default(create_page_default_answer())
        self.get_page_script: Query[GetPageInput, Page] = Query(GET_PAGE_DEFINITION)
        self.get_page_script.default(get_page_default_answer())
        self.list_pages_script: Query[ListPagesInput, PagePage] = Query(LIST_PAGES_DEFINITION)
        self.list_pages_script.default(list_pages_default_answer())
        self.update_page_script: Mutation[UpdatePageInput, Page] = Mutation(UPDATE_PAGE_DEFINITION)
        self.update_page_script.default(update_page_default_answer())
        self.delete_page_script: Mutation[DeletePageInput, Page] = Mutation(DELETE_PAGE_DEFINITION)
        self.delete_page_script.default(delete_page_default_answer())
        self.get_user_script: Query[GetUserInput, User] = Query(GET_USER_DEFINITION)
        self.get_user_script.default(get_user_default_answer())
        self.list_users_script: Query[ListUsersInput, UserPage] = Query(LIST_USERS_DEFINITION)
        self.list_users_script.default(list_users_default_answer())
        self.update_user_script: Mutation[UpdateUserInput, User] = Mutation(UPDATE_USER_DEFINITION)
        self.update_user_script.default(update_user_default_answer())
        self._connection = new_connection_with_operations(
            create_post=self.create_post_script,
            get_post=self.get_post_script,
            list_posts=self.list_posts_script,
            update_post=self.update_post_script,
            delete_post=self.delete_post_script,
            create_page=self.create_page_script,
            get_page=self.get_page_script,
            list_pages=self.list_pages_script,
            update_page=self.update_page_script,
            delete_page=self.delete_page_script,
            get_user=self.get_user_script,
            list_users=self.list_users_script,
            update_user=self.update_user_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.wordpress.wordpressmock")

__all__ = [
    "Mock",
    "create_post_created",
    "create_post_provider_rejected",
    "create_post_uncertain",
    "create_post_defect",
    "create_post_retry",
    "create_post_created_draft",
    "get_post_found",
    "get_post_not_found",
    "get_post_provider_rejected",
    "get_post_invalid_response",
    "get_post_defect",
    "get_post_retry",
    "get_post_published_post",
    "list_posts_listed",
    "list_posts_provider_rejected",
    "list_posts_invalid_response",
    "list_posts_defect",
    "list_posts_retry",
    "list_posts_published_posts",
    "update_post_updated",
    "update_post_not_found",
    "update_post_provider_rejected",
    "update_post_invalid_response",
    "update_post_defect",
    "update_post_retry",
    "update_post_default_answer",
    "delete_post_deleted",
    "delete_post_not_found",
    "delete_post_provider_rejected",
    "delete_post_invalid_response",
    "delete_post_defect",
    "delete_post_retry",
    "delete_post_default_answer",
    "create_page_created",
    "create_page_not_found",
    "create_page_provider_rejected",
    "create_page_invalid_response",
    "create_page_uncertain",
    "create_page_defect",
    "create_page_retry",
    "create_page_default_answer",
    "get_page_found",
    "get_page_not_found",
    "get_page_provider_rejected",
    "get_page_invalid_response",
    "get_page_defect",
    "get_page_retry",
    "get_page_default_answer",
    "list_pages_listed",
    "list_pages_not_found",
    "list_pages_provider_rejected",
    "list_pages_invalid_response",
    "list_pages_defect",
    "list_pages_retry",
    "list_pages_default_answer",
    "update_page_updated",
    "update_page_not_found",
    "update_page_provider_rejected",
    "update_page_invalid_response",
    "update_page_defect",
    "update_page_retry",
    "update_page_default_answer",
    "delete_page_deleted",
    "delete_page_not_found",
    "delete_page_provider_rejected",
    "delete_page_invalid_response",
    "delete_page_defect",
    "delete_page_retry",
    "delete_page_default_answer",
    "get_user_found",
    "get_user_not_found",
    "get_user_provider_rejected",
    "get_user_invalid_response",
    "get_user_defect",
    "get_user_retry",
    "get_user_default_answer",
    "list_users_listed",
    "list_users_not_found",
    "list_users_provider_rejected",
    "list_users_invalid_response",
    "list_users_defect",
    "list_users_retry",
    "list_users_default_answer",
    "update_user_updated",
    "update_user_not_found",
    "update_user_provider_rejected",
    "update_user_invalid_response",
    "update_user_defect",
    "update_user_retry",
    "update_user_default_answer",
]
