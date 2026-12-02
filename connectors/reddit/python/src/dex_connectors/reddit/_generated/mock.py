# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Comment, CommentPage, GetPostInput, GetSubredditInput, GetSubredditRulesInput, GetUserInput, ListPostCommentsInput, ListSubredditPostsInput, ListSubredditsInput, ListedPost, Post, PostPage, SearchPostsInput, SearchSubredditsInput, Subreddit, SubredditPage, SubredditRule, SubredditRules, UserProfile
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_POST_DEFINITION, GET_SUBREDDIT_DEFINITION, GET_SUBREDDIT_RULES_DEFINITION, GET_USER_DEFINITION, INVALID_RESPONSE, LISTED, LIST_POST_COMMENTS_DEFINITION, LIST_SUBREDDITS_DEFINITION, LIST_SUBREDDIT_POSTS_DEFINITION, MISSING, NOT_FOUND, POST_UNAVAILABLE, PROVIDER_REJECTED, SEARCHED, SEARCH_POSTS_DEFINITION, SEARCH_SUBREDDITS_DEFINITION, SUBREDDIT_UNAVAILABLE, UNAVAILABLE

def get_user_found(value: UserProfile, failure: Failure | None = None) -> Case[UserProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_user_found, '__module__', "dex_connectors.reddit.redditmock")

def get_user_not_found(value: UserProfile, failure: Failure | None = None) -> Case[UserProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_user_not_found, '__module__', "dex_connectors.reddit.redditmock")

def get_user_provider_rejected(value: UserProfile, failure: Failure | None = None) -> Case[UserProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_user_provider_rejected, '__module__', "dex_connectors.reddit.redditmock")

def get_user_invalid_response(value: UserProfile, failure: Failure | None = None) -> Case[UserProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_user_invalid_response, '__module__', "dex_connectors.reddit.redditmock")

def get_user_defect(value: UserProfile, failure: Failure | None = None) -> Case[UserProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_user_defect, '__module__', "dex_connectors.reddit.redditmock")

def get_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UserProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_user_retry, '__module__', "dex_connectors.reddit.redditmock")

def get_user_public_user() -> Case[UserProfile]:
    return Case.branch_result(FOUND, UserProfile(name='example_user', id='t2_abc123', comment_karma=12, link_karma=34, profile_url='https://www.reddit.com/user/example_user'))

setattr(get_user_public_user, '__module__', "dex_connectors.reddit.redditmock")

def get_subreddit_found(value: Subreddit, failure: Failure | None = None) -> Case[Subreddit]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_subreddit_found, '__module__', "dex_connectors.reddit.redditmock")

def get_subreddit_unavailable(value: Subreddit, failure: Failure | None = None) -> Case[Subreddit]:
    return Case.branch_result(UNAVAILABLE, value, failure)

setattr(get_subreddit_unavailable, '__module__', "dex_connectors.reddit.redditmock")

def get_subreddit_provider_rejected(value: Subreddit, failure: Failure | None = None) -> Case[Subreddit]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_subreddit_provider_rejected, '__module__', "dex_connectors.reddit.redditmock")

def get_subreddit_invalid_response(value: Subreddit, failure: Failure | None = None) -> Case[Subreddit]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_subreddit_invalid_response, '__module__', "dex_connectors.reddit.redditmock")

def get_subreddit_defect(value: Subreddit, failure: Failure | None = None) -> Case[Subreddit]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_subreddit_defect, '__module__', "dex_connectors.reddit.redditmock")

def get_subreddit_retry(failure: Failure, after_seconds: float = 0) -> Case[Subreddit]:
    return Case.retry(failure, after_seconds)

setattr(get_subreddit_retry, '__module__', "dex_connectors.reddit.redditmock")

def get_subreddit_public_subreddit() -> Case[Subreddit]:
    return Case.branch_result(FOUND, Subreddit(name='golang', id='t5_abc123', title='Go', subscribers=100, url='https://www.reddit.com/r/golang/'))

setattr(get_subreddit_public_subreddit, '__module__', "dex_connectors.reddit.redditmock")

def get_subreddit_rules_found(value: SubredditRules, failure: Failure | None = None) -> Case[SubredditRules]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_subreddit_rules_found, '__module__', "dex_connectors.reddit.redditmock")

def get_subreddit_rules_unavailable(value: SubredditRules, failure: Failure | None = None) -> Case[SubredditRules]:
    return Case.branch_result(UNAVAILABLE, value, failure)

setattr(get_subreddit_rules_unavailable, '__module__', "dex_connectors.reddit.redditmock")

def get_subreddit_rules_provider_rejected(value: SubredditRules, failure: Failure | None = None) -> Case[SubredditRules]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_subreddit_rules_provider_rejected, '__module__', "dex_connectors.reddit.redditmock")

def get_subreddit_rules_invalid_response(value: SubredditRules, failure: Failure | None = None) -> Case[SubredditRules]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_subreddit_rules_invalid_response, '__module__', "dex_connectors.reddit.redditmock")

def get_subreddit_rules_defect(value: SubredditRules, failure: Failure | None = None) -> Case[SubredditRules]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_subreddit_rules_defect, '__module__', "dex_connectors.reddit.redditmock")

def get_subreddit_rules_retry(failure: Failure, after_seconds: float = 0) -> Case[SubredditRules]:
    return Case.retry(failure, after_seconds)

setattr(get_subreddit_rules_retry, '__module__', "dex_connectors.reddit.redditmock")

def get_subreddit_rules_community_rules() -> Case[SubredditRules]:
    return Case.branch_result(FOUND, SubredditRules(rules=(SubredditRule(short_name='Be respectful', description='Keep discussion civil.', kind='all', violation_reason='Uncivil behavior'),)))

setattr(get_subreddit_rules_community_rules, '__module__', "dex_connectors.reddit.redditmock")

def search_subreddits_searched(value: SubredditPage, failure: Failure | None = None) -> Case[SubredditPage]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_subreddits_searched, '__module__', "dex_connectors.reddit.redditmock")

def search_subreddits_provider_rejected(value: SubredditPage, failure: Failure | None = None) -> Case[SubredditPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_subreddits_provider_rejected, '__module__', "dex_connectors.reddit.redditmock")

def search_subreddits_invalid_response(value: SubredditPage, failure: Failure | None = None) -> Case[SubredditPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_subreddits_invalid_response, '__module__', "dex_connectors.reddit.redditmock")

def search_subreddits_defect(value: SubredditPage, failure: Failure | None = None) -> Case[SubredditPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_subreddits_defect, '__module__', "dex_connectors.reddit.redditmock")

def search_subreddits_retry(failure: Failure, after_seconds: float = 0) -> Case[SubredditPage]:
    return Case.retry(failure, after_seconds)

setattr(search_subreddits_retry, '__module__', "dex_connectors.reddit.redditmock")

def search_subreddits_found_subreddits() -> Case[SubredditPage]:
    return Case.paged(SEARCHED, (SubredditPage(subreddits=(Subreddit(name='example', id='t5_abc123', title='Example', subscribers=100, url='https://www.reddit.com/r/example/'),), after='t5_abc123'), SubredditPage(subreddits=(Subreddit(name='examples', id='t5_def456', title='Examples', subscribers=50, url='https://www.reddit.com/r/examples/'),), after='t5_def456'), SubredditPage(subreddits=(Subreddit(name='examplecode', id='t5_ghi789', title='Example Code', subscribers=25, url='https://www.reddit.com/r/examplecode/'),))))

setattr(search_subreddits_found_subreddits, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddits_listed(value: SubredditPage, failure: Failure | None = None) -> Case[SubredditPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_subreddits_listed, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddits_provider_rejected(value: SubredditPage, failure: Failure | None = None) -> Case[SubredditPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_subreddits_provider_rejected, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddits_invalid_response(value: SubredditPage, failure: Failure | None = None) -> Case[SubredditPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_subreddits_invalid_response, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddits_defect(value: SubredditPage, failure: Failure | None = None) -> Case[SubredditPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_subreddits_defect, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddits_retry(failure: Failure, after_seconds: float = 0) -> Case[SubredditPage]:
    return Case.retry(failure, after_seconds)

setattr(list_subreddits_retry, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddits_popular_communities() -> Case[SubredditPage]:
    return Case.paged(LISTED, (SubredditPage(subreddits=(Subreddit(name='golang', id='t5_abc123', title='Go', subscribers=100, url='https://www.reddit.com/r/golang/'),), after='t5_abc123'), SubredditPage(subreddits=(Subreddit(name='programming', id='t5_def456', title='Programming', subscribers=80, url='https://www.reddit.com/r/programming/'),), after='t5_def456'), SubredditPage(subreddits=(Subreddit(name='learnprogramming', id='t5_ghi789', title='Learn Programming', subscribers=50, url='https://www.reddit.com/r/learnprogramming/'),))))

setattr(list_subreddits_popular_communities, '__module__', "dex_connectors.reddit.redditmock")

def list_post_comments_listed(value: CommentPage, failure: Failure | None = None) -> Case[CommentPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_post_comments_listed, '__module__', "dex_connectors.reddit.redditmock")

def list_post_comments_post_unavailable(value: CommentPage, failure: Failure | None = None) -> Case[CommentPage]:
    return Case.branch_result(POST_UNAVAILABLE, value, failure)

setattr(list_post_comments_post_unavailable, '__module__', "dex_connectors.reddit.redditmock")

def list_post_comments_provider_rejected(value: CommentPage, failure: Failure | None = None) -> Case[CommentPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_post_comments_provider_rejected, '__module__', "dex_connectors.reddit.redditmock")

def list_post_comments_invalid_response(value: CommentPage, failure: Failure | None = None) -> Case[CommentPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_post_comments_invalid_response, '__module__', "dex_connectors.reddit.redditmock")

def list_post_comments_defect(value: CommentPage, failure: Failure | None = None) -> Case[CommentPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_post_comments_defect, '__module__', "dex_connectors.reddit.redditmock")

def list_post_comments_retry(failure: Failure, after_seconds: float = 0) -> Case[CommentPage]:
    return Case.retry(failure, after_seconds)

setattr(list_post_comments_retry, '__module__', "dex_connectors.reddit.redditmock")

def list_post_comments_sample_comments() -> Case[CommentPage]:
    return Case.branch_result(LISTED, CommentPage(comments=(Comment(id='t1_abc123', parent_id='t3_abc123', author='example_user', body='Sample comment', permalink='https://www.reddit.com/r/example/comments/abc123/_/abc123/', score=3),)))

setattr(list_post_comments_sample_comments, '__module__', "dex_connectors.reddit.redditmock")

def get_post_found(value: Post, failure: Failure | None = None) -> Case[Post]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_post_found, '__module__', "dex_connectors.reddit.redditmock")

def get_post_missing(value: Post, failure: Failure | None = None) -> Case[Post]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_post_missing, '__module__', "dex_connectors.reddit.redditmock")

def get_post_provider_rejected(value: Post, failure: Failure | None = None) -> Case[Post]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_post_provider_rejected, '__module__', "dex_connectors.reddit.redditmock")

def get_post_invalid_response(value: Post, failure: Failure | None = None) -> Case[Post]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_post_invalid_response, '__module__', "dex_connectors.reddit.redditmock")

def get_post_defect(value: Post, failure: Failure | None = None) -> Case[Post]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_post_defect, '__module__', "dex_connectors.reddit.redditmock")

def get_post_retry(failure: Failure, after_seconds: float = 0) -> Case[Post]:
    return Case.retry(failure, after_seconds)

setattr(get_post_retry, '__module__', "dex_connectors.reddit.redditmock")

def get_post_found_default() -> Case[Post]:
    return Case.branch_result(FOUND, Post(id='t3_abc123', title='Example post', subreddit='example', permalink='/r/example/comments/abc123/example_post/', score=42))

setattr(get_post_found_default, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddit_posts_listed(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_subreddit_posts_listed, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddit_posts_subreddit_unavailable(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(SUBREDDIT_UNAVAILABLE, value, failure)

setattr(list_subreddit_posts_subreddit_unavailable, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddit_posts_provider_rejected(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_subreddit_posts_provider_rejected, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddit_posts_invalid_response(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_subreddit_posts_invalid_response, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddit_posts_defect(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_subreddit_posts_defect, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddit_posts_retry(failure: Failure, after_seconds: float = 0) -> Case[PostPage]:
    return Case.retry(failure, after_seconds)

setattr(list_subreddit_posts_retry, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddit_posts_newest_three_pages() -> Case[PostPage]:
    return Case.paged(LISTED, (PostPage(posts=(ListedPost(id='t3_1a0001', title='Weekly questions thread', subreddit='golang', author='example_moderator', permalink='https://www.reddit.com/r/golang/comments/1a0001/weekly_questions_thread/', is_self=True, self_text='Ask small questions here.', score=12, comment_count=40, created_at=datetime.fromisoformat("2026-11-09T08:00:00Z".replace('Z', '+00:00')), is_over18=False, is_spoiler=False, is_stickied=True), ListedPost(id='t3_1a0003', title='How do generics interact with interfaces?', subreddit='golang', author='example_author_one', permalink='https://www.reddit.com/r/golang/comments/1a0003/how_do_generics_interact_with_interfaces/', is_self=True, self_text='I want a generic Map function that also accepts an interface type.', score=25, comment_count=9, created_at=datetime.fromisoformat("2026-11-12T16:30:00Z".replace('Z', '+00:00')), is_over18=False, is_spoiler=False, is_stickied=False), ListedPost(id='t3_1a0002', title='A walkthrough of the new release notes', subreddit='golang', author='example_author_two', permalink='https://www.reddit.com/r/golang/comments/1a0002/a_walkthrough_of_the_new_release_notes/', link_url='https://example.com/blog/release-notes', is_self=False, score=31, comment_count=4, created_at=datetime.fromisoformat("2026-11-12T09:15:00Z".replace('Z', '+00:00')), is_over18=False, is_spoiler=False, is_stickied=False)), after='t3_1a0002'), PostPage(posts=(ListedPost(id='t3_1a0002', title='A walkthrough of the new release notes', subreddit='golang', author='example_author_two', permalink='https://www.reddit.com/r/golang/comments/1a0002/a_walkthrough_of_the_new_release_notes/', link_url='https://example.com/blog/release-notes', is_self=False, score=31, comment_count=4, created_at=datetime.fromisoformat("2026-11-12T09:15:00Z".replace('Z', '+00:00')), is_over18=False, is_spoiler=False, is_stickied=False), ListedPost(id='t3_19zzz9', title='Generic constraints with comparable', subreddit='golang', author='example_author_three', permalink='https://www.reddit.com/r/golang/comments/19zzz9/generic_constraints_with_comparable/', is_self=True, self_text='When should a type parameter use comparable instead of any?', score=18, comment_count=6, created_at=datetime.fromisoformat("2026-11-11T20:45:00Z".replace('Z', '+00:00')), is_over18=False, is_spoiler=False, is_stickied=False)), after='t3_19zzz9'), PostPage(posts=(ListedPost(id='t3_19zzz5', title='Profiling a slow test suite', subreddit='golang', author='example_author_four', permalink='https://www.reddit.com/r/golang/comments/19zzz5/profiling_a_slow_test_suite/', is_self=True, self_text='Which profiler flags help most with slow tests?', score=7, comment_count=3, created_at=datetime.fromisoformat("2026-11-10T11:00:00Z".replace('Z', '+00:00')), is_over18=False, is_spoiler=False, is_stickied=False),))))

setattr(list_subreddit_posts_newest_three_pages, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddit_posts_subreddit_missing() -> Case[PostPage]:
    return Case.branch_result(SUBREDDIT_UNAVAILABLE, PostPage(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "listSubredditPosts", "Reddit reports the subreddit missing, banned, private, or restricted."))

setattr(list_subreddit_posts_subreddit_missing, '__module__', "dex_connectors.reddit.redditmock")

def list_subreddit_posts_listing_rejected() -> Case[PostPage]:
    return Case.branch_result(PROVIDER_REJECTED, PostPage(), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "listSubredditPosts", "Reddit rejected HTTP 403"))

setattr(list_subreddit_posts_listing_rejected, '__module__', "dex_connectors.reddit.redditmock")

def search_posts_searched(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_posts_searched, '__module__', "dex_connectors.reddit.redditmock")

def search_posts_subreddit_unavailable(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(SUBREDDIT_UNAVAILABLE, value, failure)

setattr(search_posts_subreddit_unavailable, '__module__', "dex_connectors.reddit.redditmock")

def search_posts_provider_rejected(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_posts_provider_rejected, '__module__', "dex_connectors.reddit.redditmock")

def search_posts_invalid_response(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_posts_invalid_response, '__module__', "dex_connectors.reddit.redditmock")

def search_posts_defect(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_posts_defect, '__module__', "dex_connectors.reddit.redditmock")

def search_posts_retry(failure: Failure, after_seconds: float = 0) -> Case[PostPage]:
    return Case.retry(failure, after_seconds)

setattr(search_posts_retry, '__module__', "dex_connectors.reddit.redditmock")

def search_posts_newest_matches_three_pages() -> Case[PostPage]:
    return Case.paged(SEARCHED, (PostPage(posts=(ListedPost(id='t3_1a0004', title='Generics performance compared with interfaces', subreddit='golang', author='example_author_five', permalink='https://www.reddit.com/r/golang/comments/1a0004/generics_performance_compared_with_interfaces/', link_url='https://example.com/benchmarks/generics', is_self=False, score=44, comment_count=15, created_at=datetime.fromisoformat("2026-11-13T10:00:00Z".replace('Z', '+00:00')), is_over18=False, is_spoiler=False, is_stickied=False), ListedPost(id='t3_1a0003', title='How do generics interact with interfaces?', subreddit='golang', author='example_author_one', permalink='https://www.reddit.com/r/golang/comments/1a0003/how_do_generics_interact_with_interfaces/', is_self=True, self_text='I want a generic Map function that also accepts an interface type.', score=25, comment_count=9, created_at=datetime.fromisoformat("2026-11-12T16:30:00Z".replace('Z', '+00:00')), is_over18=False, is_spoiler=False, is_stickied=False), ListedPost(id='t3_1a0001', title='Weekly questions thread', subreddit='golang', author='example_moderator', permalink='https://www.reddit.com/r/golang/comments/1a0001/weekly_questions_thread/', is_self=True, self_text='Ask small questions here, including generics questions.', score=12, comment_count=40, created_at=datetime.fromisoformat("2026-11-09T08:00:00Z".replace('Z', '+00:00')), is_over18=False, is_spoiler=False, is_stickied=True)), after='t3_1a0001'), PostPage(posts=(ListedPost(id='t3_1a0001', title='Weekly questions thread', subreddit='golang', author='example_moderator', permalink='https://www.reddit.com/r/golang/comments/1a0001/weekly_questions_thread/', is_self=True, self_text='Ask small questions here, including generics questions.', score=12, comment_count=40, created_at=datetime.fromisoformat("2026-11-09T08:00:00Z".replace('Z', '+00:00')), is_over18=False, is_spoiler=False, is_stickied=True), ListedPost(id='t3_19zzx1', title='Type inference surprises with generic functions', subreddit='golang', author='example_author_six', permalink='https://www.reddit.com/r/golang/comments/19zzx1/type_inference_surprises_with_generic_functions/', is_self=True, self_text='Inference failed until I named the type argument.', score=9, comment_count=2, created_at=datetime.fromisoformat("2026-11-08T14:20:00Z".replace('Z', '+00:00')), is_over18=False, is_spoiler=False, is_stickied=False)), after='t3_19zzx1'), PostPage(posts=(ListedPost(id='t3_19zzw0', title='Generic data structures one year later', subreddit='golang', author='example_author_seven', permalink='https://www.reddit.com/r/golang/comments/19zzw0/generic_data_structures_one_year_later/', link_url='https://example.com/articles/generic-data-structures', is_self=False, score=51, comment_count=22, created_at=datetime.fromisoformat("2026-11-02T18:05:00Z".replace('Z', '+00:00')), is_over18=False, is_spoiler=False, is_stickied=False),))))

setattr(search_posts_newest_matches_three_pages, '__module__', "dex_connectors.reddit.redditmock")

def search_posts_search_subreddit_missing() -> Case[PostPage]:
    return Case.branch_result(SUBREDDIT_UNAVAILABLE, PostPage(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "searchPosts", "Reddit reports the subreddit missing, banned, private, or restricted."))

setattr(search_posts_search_subreddit_missing, '__module__', "dex_connectors.reddit.redditmock")

def search_posts_search_rejected() -> Case[PostPage]:
    return Case.branch_result(PROVIDER_REJECTED, PostPage(), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "searchPosts", "Reddit rejected HTTP 403"))

setattr(search_posts_search_rejected, '__module__', "dex_connectors.reddit.redditmock")


class Mock:

    def __init__(self, connection_name: str = "reddit") -> None:
        self.get_user_script: Query[GetUserInput, UserProfile] = Query(GET_USER_DEFINITION)
        self.get_user_script.default(get_user_public_user())
        self.get_subreddit_script: Query[GetSubredditInput, Subreddit] = Query(GET_SUBREDDIT_DEFINITION)
        self.get_subreddit_script.default(get_subreddit_public_subreddit())
        self.get_subreddit_rules_script: Query[GetSubredditRulesInput, SubredditRules] = Query(GET_SUBREDDIT_RULES_DEFINITION)
        self.get_subreddit_rules_script.default(get_subreddit_rules_community_rules())
        self.search_subreddits_script: Query[SearchSubredditsInput, SubredditPage] = Query(SEARCH_SUBREDDITS_DEFINITION)
        self.search_subreddits_script.default(search_subreddits_found_subreddits())
        self.list_subreddits_script: Query[ListSubredditsInput, SubredditPage] = Query(LIST_SUBREDDITS_DEFINITION)
        self.list_subreddits_script.default(list_subreddits_popular_communities())
        self.list_post_comments_script: Query[ListPostCommentsInput, CommentPage] = Query(LIST_POST_COMMENTS_DEFINITION)
        self.list_post_comments_script.default(list_post_comments_sample_comments())
        self.get_post_script: Query[GetPostInput, Post] = Query(GET_POST_DEFINITION)
        self.get_post_script.default(get_post_found_default())
        self.list_subreddit_posts_script: Query[ListSubredditPostsInput, PostPage] = Query(LIST_SUBREDDIT_POSTS_DEFINITION)
        self.list_subreddit_posts_script.default(list_subreddit_posts_newest_three_pages())
        self.search_posts_script: Query[SearchPostsInput, PostPage] = Query(SEARCH_POSTS_DEFINITION)
        self.search_posts_script.default(search_posts_newest_matches_three_pages())
        self._connection = new_connection_with_operations(
            get_user=self.get_user_script,
            get_subreddit=self.get_subreddit_script,
            get_subreddit_rules=self.get_subreddit_rules_script,
            search_subreddits=self.search_subreddits_script,
            list_subreddits=self.list_subreddits_script,
            list_post_comments=self.list_post_comments_script,
            get_post=self.get_post_script,
            list_subreddit_posts=self.list_subreddit_posts_script,
            search_posts=self.search_posts_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.reddit.redditmock")

__all__ = [
    "Mock",
    "get_user_found",
    "get_user_not_found",
    "get_user_provider_rejected",
    "get_user_invalid_response",
    "get_user_defect",
    "get_user_retry",
    "get_user_public_user",
    "get_subreddit_found",
    "get_subreddit_unavailable",
    "get_subreddit_provider_rejected",
    "get_subreddit_invalid_response",
    "get_subreddit_defect",
    "get_subreddit_retry",
    "get_subreddit_public_subreddit",
    "get_subreddit_rules_found",
    "get_subreddit_rules_unavailable",
    "get_subreddit_rules_provider_rejected",
    "get_subreddit_rules_invalid_response",
    "get_subreddit_rules_defect",
    "get_subreddit_rules_retry",
    "get_subreddit_rules_community_rules",
    "search_subreddits_searched",
    "search_subreddits_provider_rejected",
    "search_subreddits_invalid_response",
    "search_subreddits_defect",
    "search_subreddits_retry",
    "search_subreddits_found_subreddits",
    "list_subreddits_listed",
    "list_subreddits_provider_rejected",
    "list_subreddits_invalid_response",
    "list_subreddits_defect",
    "list_subreddits_retry",
    "list_subreddits_popular_communities",
    "list_post_comments_listed",
    "list_post_comments_post_unavailable",
    "list_post_comments_provider_rejected",
    "list_post_comments_invalid_response",
    "list_post_comments_defect",
    "list_post_comments_retry",
    "list_post_comments_sample_comments",
    "get_post_found",
    "get_post_missing",
    "get_post_provider_rejected",
    "get_post_invalid_response",
    "get_post_defect",
    "get_post_retry",
    "get_post_found_default",
    "list_subreddit_posts_listed",
    "list_subreddit_posts_subreddit_unavailable",
    "list_subreddit_posts_provider_rejected",
    "list_subreddit_posts_invalid_response",
    "list_subreddit_posts_defect",
    "list_subreddit_posts_retry",
    "list_subreddit_posts_newest_three_pages",
    "list_subreddit_posts_subreddit_missing",
    "list_subreddit_posts_listing_rejected",
    "search_posts_searched",
    "search_posts_subreddit_unavailable",
    "search_posts_provider_rejected",
    "search_posts_invalid_response",
    "search_posts_defect",
    "search_posts_retry",
    "search_posts_newest_matches_three_pages",
    "search_posts_search_subreddit_missing",
    "search_posts_search_rejected",
]
