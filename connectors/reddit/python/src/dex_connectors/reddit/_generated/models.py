# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from datetime import UTC, datetime
from typing import Any

from .timestamps import parse_go_datetime, validate_go_datetime

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# GetUserInput identifies a public profile by username without u/.
@dataclass(frozen=True, slots=True)
class GetUserInput:
    # Username is the case-insensitive Reddit account name.
    username: str = ''


setattr(GetUserInput, '__module__', 'dex_connectors.reddit.models')


# UserProfile contains public account metadata.
@dataclass(frozen=True, slots=True)
class UserProfile:
    # Name is the account's provider spelling.
    name: str = ''
    # ID is the full t2_ account ID.
    id: str = ''
    # CommentKarma is the account's current comment karma.
    comment_karma: int = _dataclass_field(default=0, metadata={'dex_json_name': 'commentKarma'})
    # LinkKarma is the account's current post karma.
    link_karma: int = _dataclass_field(default=0, metadata={'dex_json_name': 'linkKarma'})
    # ProfileURL links to the public Reddit profile.
    profile_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'profileUrl'})


setattr(UserProfile, '__module__', 'dex_connectors.reddit.models')


# GetSubredditInput identifies one public community without r/.
@dataclass(frozen=True, slots=True)
class GetSubredditInput:
    # Subreddit is the community name.
    subreddit: str = ''


setattr(GetSubredditInput, '__module__', 'dex_connectors.reddit.models')


# Subreddit contains public community details.
@dataclass(frozen=True, slots=True)
class Subreddit:
    # Name is the provider's community spelling without r/.
    name: str = ''
    # ID is the full t5_ community ID.
    id: str = ''
    # Title is the community's display title.
    title: str = ''
    # Description is the public description as plain text.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Subscribers is the current subscriber count.
    subscribers: int = 0
    # URL links to the community on Reddit.
    url: str = ''


setattr(Subreddit, '__module__', 'dex_connectors.reddit.models')


# GetSubredditRulesInput identifies a community whose public rules to read.
@dataclass(frozen=True, slots=True)
class GetSubredditRulesInput:
    # Subreddit is the community name without r/.
    subreddit: str = ''


setattr(GetSubredditRulesInput, '__module__', 'dex_connectors.reddit.models')


# SubredditRule describes a community posting or commenting rule.
@dataclass(frozen=True, slots=True)
class SubredditRule:
    # ShortName is the rule's displayed title.
    short_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'shortName'})
    # Description is the public rule explanation.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Kind is all, link, or comment, identifying where the rule applies.
    kind: str = ''
    # ViolationReason is the public report reason when provided.
    violation_reason: str = _dataclass_field(default='', metadata={'dex_json_name': 'violationReason', 'dex_json_omit_default': True})


setattr(SubredditRule, '__module__', 'dex_connectors.reddit.models')


# SubredditRules contains one community's public rules in provider order.
@dataclass(frozen=True, slots=True)
class SubredditRules:
    # Rules can be empty when moderators have not configured public rules.
    rules: tuple[SubredditRule, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'rules', _replace_nil_slices(self.rules, 1))


SubredditRules.__annotations__['rules'] = tuple[SubredditRule, ...] | None
SubredditRules.__dataclass_fields__['rules'].type = tuple[SubredditRule, ...] | None
setattr(SubredditRules, '__module__', 'dex_connectors.reddit.models')


# SearchSubredditsInput selects one page of public community search results.
@dataclass(frozen=True, slots=True)
class SearchSubredditsInput:
    # Query matches community names and descriptions; it must not be blank.
    query: str = ''
    # Limit is 1 through 100; zero uses Reddit's default of 25.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is a full t5_ cursor from the preceding page; blank starts at the first page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SearchSubredditsInput, '__module__', 'dex_connectors.reddit.models')


# SubredditPage contains one page in Reddit's result order.
@dataclass(frozen=True, slots=True)
class SubredditPage:
    # Subreddits are the communities returned on this page.
    subreddits: tuple[Subreddit, ...] = ()
    # After is the next cursor, or blank at the end.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'subreddits', _replace_nil_slices(self.subreddits, 1))


SubredditPage.__annotations__['subreddits'] = tuple[Subreddit, ...] | None
SubredditPage.__dataclass_fields__['subreddits'].type = tuple[Subreddit, ...] | None
setattr(SubredditPage, '__module__', 'dex_connectors.reddit.models')


# ListSubredditsInput selects one page from a public community directory.
@dataclass(frozen=True, slots=True)
class ListSubredditsInput:
    # Directory is popular, new, or default; blank selects popular.
    directory: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is 1 through 100; zero uses Reddit's default of 25.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is a full t5_ cursor from the preceding page; blank starts at the first page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListSubredditsInput, '__module__', 'dex_connectors.reddit.models')


# ListPostCommentsInput identifies a post and bounds its top-level comment page.
@dataclass(frozen=True, slots=True)
class ListPostCommentsInput:
    # PostID is the full t3_ post ID.
    post_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'postId'})
    # Limit is 1 through 100; zero selects 25.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListPostCommentsInput, '__module__', 'dex_connectors.reddit.models')


# Comment contains public comment text and metadata.
@dataclass(frozen=True, slots=True)
class Comment:
    # ID is the full t1_ comment ID.
    id: str = ''
    # ParentID identifies the containing post by its full t3_ ID.
    parent_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'parentId'})
    # Author is the account name or [deleted].
    author: str = ''
    # Body is untrusted Markdown text.
    body: str = ''
    # Permalink links to the comment on Reddit.
    permalink: str = ''
    # Score is the current vote score.
    score: int = 0


setattr(Comment, '__module__', 'dex_connectors.reddit.models')


# CommentPage contains only top-level comments returned for one post.
@dataclass(frozen=True, slots=True)
class CommentPage:
    # Comments are the top-level comments in Reddit's returned order.
    comments: tuple[Comment, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'comments', _replace_nil_slices(self.comments, 1))


CommentPage.__annotations__['comments'] = tuple[Comment, ...] | None
CommentPage.__dataclass_fields__['comments'].type = tuple[Comment, ...] | None
setattr(CommentPage, '__module__', 'dex_connectors.reddit.models')


# GetPostInput names a Reddit post by its full t3_ ID.
@dataclass(frozen=True, slots=True)
class GetPostInput:
    # PostID is the full t3_ ID copied from the Reddit post URL or API.
    post_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'postId'})


setattr(GetPostInput, '__module__', 'dex_connectors.reddit.models')


# Post contains bounded public metadata for one Reddit post.
@dataclass(frozen=True, slots=True)
class Post:
    # ID is the full t3_ post ID.
    id: str = ''
    # Title is the post's current title.
    title: str = ''
    # Subreddit is the community name without r/.
    subreddit: str = ''
    # Permalink is the relative Reddit post URL.
    permalink: str = ''
    # Score is the current vote score, which may change.
    score: int = 0


setattr(Post, '__module__', 'dex_connectors.reddit.models')


# ListSubredditPostsInput selects one page of posts from one subreddit or several joined with +.
@dataclass(frozen=True, slots=True)
class ListSubredditPostsInput:
    # Subreddit is one community name without r/, such as golang, or up to 10 names joined with +, such as
    # golang+programming. Each name has 2 to 21 letters, digits, or underscores and does not start with an underscore.
    subreddit: str = ''
    # Sort orders the listing: new, hot, top, or rising. Blank lists new posts, newest first.
    sort: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # TimeWindow limits a top listing to posts from the last hour, day, week, month, or year, or all time.
    # Only the top sort accepts it; blank then reads the last day. Every other sort requires it blank.
    time_window: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'timeWindow', 'dex_json_omit_default': True})
    # Limit is the most posts on the page, 1 through 100; blank or 0 reads 25. Reddit may return fewer posts
    # while After still continues the listing.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the previous page's After cursor, a full t3_ post ID. Blank reads the first page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListSubredditPostsInput, '__module__', 'dex_connectors.reddit.models')


# ListedPost contains bounded public metadata for one post on a listing or search page.
@dataclass(frozen=True, slots=True)
class ListedPost:
    # ID is the full t3_ post ID, which getPost also accepts.
    id: str = ''
    # Title is the post's current title.
    title: str = ''
    # Subreddit is the community name without r/.
    subreddit: str = ''
    # Author is the poster's username without /u/, or [deleted] after the account was deleted.
    author: str = ''
    # Permalink is the absolute https://www.reddit.com URL of the post's comments page.
    permalink: str = ''
    # LinkURL is the absolute URL a link post points to, such as an article or an image. It is empty for a
    # self post and when Reddit's value is not an HTTP or HTTPS URL.
    link_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'linkUrl', 'dex_json_omit_default': True})
    # IsSelf is true for a text post, whose body is SelfText, and false for a link post.
    is_self: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isSelf'})
    # SelfText is a text post's body as plain text in the author's Markdown, never HTML, cut to at most
    # MaxSelfTextBytes. It is empty for link posts and empty text posts.
    self_text: str = _dataclass_field(default='', metadata={'dex_json_name': 'selfText', 'dex_json_omit_default': True})
    # IsSelfTextTruncated reports that SelfText was cut at MaxSelfTextBytes.
    is_self_text_truncated: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isSelfTextTruncated', 'dex_json_omit_default': True})
    # Score is the current vote score, which may change.
    score: int = 0
    # CommentCount is the current number of comments, which may change.
    comment_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'commentCount'})
    # CreatedAt is when the post was created, in UTC to the second.
    created_at: datetime = _dataclass_field(default_factory=lambda: datetime.min.replace(tzinfo=UTC), metadata={'dex_json_name': 'createdAt', 'dex_json_format': 'rfc3339'})
    # IsOver18 is true when the post is marked NSFW, for adults only.
    is_over18: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isOver18'})
    # IsSpoiler is true when the post is marked as a spoiler.
    is_spoiler: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isSpoiler'})
    # IsStickied is true when moderators pinned the post to the top of its subreddit.
    is_stickied: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isStickied'})

    def __post_init__(self) -> None:
        if isinstance(self.created_at, str):
            object.__setattr__(self, 'created_at', parse_go_datetime(self.created_at, 'created_at'))
        elif self.created_at is not None:
            validate_go_datetime(self.created_at, 'created_at')


setattr(ListedPost, '__module__', 'dex_connectors.reddit.models')


# PostPage is one page of posts from a subreddit listing or a search.
@dataclass(frozen=True, slots=True)
class PostPage:
    # Posts are the page's posts in Reddit's order for the requested sort. A post can appear on two pages
    # when the listing changes between reads, so deduplicate by ID.
    posts: tuple[ListedPost, ...] = ()
    # After continues to the next page when non-blank: pass it as the next input's After. Blank means
    # Reddit returned the last page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'posts', _replace_nil_slices(self.posts, 1))


PostPage.__annotations__['posts'] = tuple[ListedPost, ...] | None
PostPage.__dataclass_fields__['posts'].type = tuple[ListedPost, ...] | None
setattr(PostPage, '__module__', 'dex_connectors.reddit.models')


# SearchPostsInput selects one page of Reddit search results for posts.
@dataclass(frozen=True, slots=True)
class SearchPostsInput:
    # Query is the search text Reddit matches against posts, such as generics, at most 512 characters.
    # It is sent to Reddit unchanged and must not be blank.
    query: str = ''
    # Subreddit restricts the search to one community, named without r/, such as golang. Blank searches all
    # of Reddit.
    subreddit: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Sort orders the results: new, relevance, top, hot, or comments, which puts the most commented posts
    # first. Blank returns the newest matching posts first.
    sort: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # TimeWindow limits the results to posts from the last hour, day, week, month, or year, or all time.
    # Blank searches all time.
    time_window: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'timeWindow', 'dex_json_omit_default': True})
    # Limit is the most posts on the page, 1 through 100; blank or 0 reads 25. Reddit may return fewer posts
    # while After still continues the results.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the previous page's After cursor, a full t3_ post ID. Blank reads the first page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SearchPostsInput, '__module__', 'dex_connectors.reddit.models')
