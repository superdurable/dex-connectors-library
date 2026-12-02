# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# CreatePostInput creates a draft by default or publishes immediately when Status is publish.
@dataclass(frozen=True, slots=True)
class CreatePostInput:
    # Title is the nonempty post title, entered as plain text or permitted HTML.
    title: str = ''
    # Content is the post body in the site's accepted HTML or block format.
    content: str = ''
    # Status is draft or publish; empty defaults to draft.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreatePostInput, '__module__', 'dex_connectors.wordpress.models')


# CreatedPost identifies a post created by WordPress without persisting its content.
@dataclass(frozen=True, slots=True)
class CreatedPost:
    # ID is the stable numeric WordPress post ID.
    id: int = 0
    # Status is the status WordPress assigned to the new post.
    status: str = ''


setattr(CreatedPost, '__module__', 'dex_connectors.wordpress.models')


# GetPostInput selects one numeric WordPress post ID.
@dataclass(frozen=True, slots=True)
class GetPostInput:
    # PostID is a positive ID from WordPress Posts or the REST API.
    post_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'postId'})


setattr(GetPostInput, '__module__', 'dex_connectors.wordpress.models')


# RenderedText holds provider HTML. Escape or sanitize it before embedding in another page.
@dataclass(frozen=True, slots=True)
class RenderedText:
    # Rendered is WordPress's rendered HTML, not plain text.
    rendered: str = ''


setattr(RenderedText, '__module__', 'dex_connectors.wordpress.models')


# Post is a published WordPress post. Title and Content contain untrusted provider HTML.
@dataclass(frozen=True, slots=True)
class Post:
    # ID is the stable numeric WordPress post ID.
    id: int = 0
    # Slug is the current URL slug and can change after an edit.
    slug: str = ''
    # Status is publish for a post returned by these operations.
    status: str = ''
    # Link is the provider's public post URL.
    link: str = ''
    # Title is the rendered title HTML.
    title: RenderedText = _dataclass_field(default_factory=RenderedText)
    # Content is the rendered body HTML.
    content: RenderedText = _dataclass_field(default_factory=RenderedText)
    # DateGMT is WordPress's UTC publication time without a zone suffix.
    date_gmt: str = _dataclass_field(default='', metadata={'dex_json_name': 'dateGMT'})


setattr(Post, '__module__', 'dex_connectors.wordpress.models')


# ListPostsInput selects one published-post page.
@dataclass(frozen=True, slots=True)
class ListPostsInput:
    # Page is one-based; zero selects page one.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is 1 through 100; zero selects WordPress's default of ten.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # After is an RFC 3339 publication instant; empty has no lower bound.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListPostsInput, '__module__', 'dex_connectors.wordpress.models')


# PostPage is one published-post page and WordPress's total-count headers.
@dataclass(frozen=True, slots=True)
class PostPage:
    # Posts contains this page in WordPress's order, possibly empty.
    posts: tuple[Post, ...] = ()
    # Page is the one-based page requested.
    page: int = 0
    # Total is the matching post count reported by WordPress.
    total: int = 0
    # TotalPages is the page count reported by WordPress.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'posts', _replace_nil_slices(self.posts, 1))


PostPage.__annotations__['posts'] = tuple[Post, ...] | None
PostPage.__dataclass_fields__['posts'].type = tuple[Post, ...] | None
setattr(PostPage, '__module__', 'dex_connectors.wordpress.models')


# UpdatePostInput replaces a post's editorial fields.
@dataclass(frozen=True, slots=True)
class UpdatePostInput:
    # PostID identifies the post.
    post_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'postId'})
    # Title is the replacement title, which may contain HTML.
    title: str = ''
    # Content is the replacement body, which may contain HTML.
    content: str = ''
    # Status is draft or publish.
    status: str = ''


setattr(UpdatePostInput, '__module__', 'dex_connectors.wordpress.models')


# DeletePostInput identifies a post to move to Trash.
@dataclass(frozen=True, slots=True)
class DeletePostInput:
    # PostID identifies the post.
    post_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'postId'})


setattr(DeletePostInput, '__module__', 'dex_connectors.wordpress.models')


# CreatePageInput describes a new page.
@dataclass(frozen=True, slots=True)
class CreatePageInput:
    # Title is the page title.
    title: str = ''
    # Content is the page body.
    content: str = ''
    # Status is draft or publish; blank uses draft.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreatePageInput, '__module__', 'dex_connectors.wordpress.models')


# Page is a WordPress page summary with untrusted rendered HTML.
@dataclass(frozen=True, slots=True)
class Page:
    # ID is the stable numeric page ID.
    id: int = 0
    # Slug is the mutable URL slug.
    slug: str = ''
    # Status is the current publication status.
    status: str = ''
    # Link is the public page URL when published.
    link: str = ''
    # Title contains untrusted rendered HTML.
    title: RenderedText = _dataclass_field(default_factory=RenderedText)


setattr(Page, '__module__', 'dex_connectors.wordpress.models')


# GetPageInput identifies one page.
@dataclass(frozen=True, slots=True)
class GetPageInput:
    # PageID identifies the page.
    page_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageId'})


setattr(GetPageInput, '__module__', 'dex_connectors.wordpress.models')


# ListPagesInput selects a page of pages.
@dataclass(frozen=True, slots=True)
class ListPagesInput:
    # Page is one-based; zero uses the provider default.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is at most 100; zero uses the provider default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListPagesInput, '__module__', 'dex_connectors.wordpress.models')


# PagePage contains one page of provider pages.
@dataclass(frozen=True, slots=True)
class PagePage:
    # Pages contains the returned pages, possibly none.
    pages: tuple[Page, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'pages', _replace_nil_slices(self.pages, 1))


PagePage.__annotations__['pages'] = tuple[Page, ...] | None
PagePage.__dataclass_fields__['pages'].type = tuple[Page, ...] | None
setattr(PagePage, '__module__', 'dex_connectors.wordpress.models')


# UpdatePageInput replaces a page's editorial fields.
@dataclass(frozen=True, slots=True)
class UpdatePageInput:
    # PageID identifies the page.
    page_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageId'})
    # Title is the replacement title.
    title: str = ''
    # Content is the replacement body.
    content: str = ''
    # Status is draft or publish.
    status: str = ''


setattr(UpdatePageInput, '__module__', 'dex_connectors.wordpress.models')


# DeletePageInput identifies a page to move to Trash.
@dataclass(frozen=True, slots=True)
class DeletePageInput:
    # PageID identifies the page.
    page_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageId'})


setattr(DeletePageInput, '__module__', 'dex_connectors.wordpress.models')


# GetUserInput identifies one user.
@dataclass(frozen=True, slots=True)
class GetUserInput:
    # UserID identifies the user.
    user_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'userId'})


setattr(GetUserInput, '__module__', 'dex_connectors.wordpress.models')


# User is a public WordPress user summary; it never contains a password.
@dataclass(frozen=True, slots=True)
class User:
    # ID is the stable numeric user ID.
    id: int = 0
    # Name is the displayed user name.
    name: str = ''
    # Slug is the public author slug.
    slug: str = ''


setattr(User, '__module__', 'dex_connectors.wordpress.models')


# ListUsersInput selects a user page.
@dataclass(frozen=True, slots=True)
class ListUsersInput:
    # Page is one-based; zero uses the provider default.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is at most 100; zero uses the provider default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListUsersInput, '__module__', 'dex_connectors.wordpress.models')


# UserPage contains one page of users.
@dataclass(frozen=True, slots=True)
class UserPage:
    # Users contains the returned users, possibly none.
    users: tuple[User, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'users', _replace_nil_slices(self.users, 1))


UserPage.__annotations__['users'] = tuple[User, ...] | None
UserPage.__dataclass_fields__['users'].type = tuple[User, ...] | None
setattr(UserPage, '__module__', 'dex_connectors.wordpress.models')


# UpdateUserInput replaces one user's display name.
@dataclass(frozen=True, slots=True)
class UpdateUserInput:
    # UserID identifies the user.
    user_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'userId'})
    # Name is the replacement display name.
    name: str = ''


setattr(UpdateUserInput, '__module__', 'dex_connectors.wordpress.models')
