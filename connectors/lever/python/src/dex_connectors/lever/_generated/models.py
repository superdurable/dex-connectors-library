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


# ListOpportunitiesInput selects one page from the Lever opportunities list.
@dataclass(frozen=True, slots=True)
class ListOpportunitiesInput:
    # Offset is blank for the first page or the previous NextOffset value.
    offset: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Email filters by a contact email; blank includes all contacts.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # StageID filters by the current stage UID; blank includes all stages.
    stage_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'stageId', 'dex_json_omit_default': True})
    # Limit caps a page at 100; zero uses Lever's default page size.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListOpportunitiesInput, '__module__', 'dex_connectors.lever.models')


# OpportunityStage excludes contact details, resumes, and notes.
@dataclass(frozen=True, slots=True)
class OpportunityStage:
    # ID is the Lever opportunity UID.
    id: str = ''
    # Name is the candidate display name.
    name: str = ''
    # Stage is the current pipeline stage UID.
    stage: str = ''


setattr(OpportunityStage, '__module__', 'dex_connectors.lever.models')


# OpportunitiesPage contains selected non-secret opportunity fields and a cursor.
@dataclass(frozen=True, slots=True)
class OpportunitiesPage:
    # Opportunities excludes contact details, resumes, and notes.
    opportunities: tuple[OpportunityStage, ...] = ()
    # NextOffset is blank at the final page.
    next_offset: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextOffset'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'opportunities', _replace_nil_slices(self.opportunities, 1))


OpportunitiesPage.__annotations__['opportunities'] = tuple[OpportunityStage, ...] | None
OpportunitiesPage.__dataclass_fields__['opportunities'].type = tuple[OpportunityStage, ...] | None
setattr(OpportunitiesPage, '__module__', 'dex_connectors.lever.models')


# GetOpportunityInput selects an opportunity by its non-secret Lever ID.
@dataclass(frozen=True, slots=True)
class GetOpportunityInput:
    # OpportunityID is the ID shown in Lever Opportunities or returned by the API.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})


setattr(GetOpportunityInput, '__module__', 'dex_connectors.lever.models')


# GetPostingInput identifies one job posting.
@dataclass(frozen=True, slots=True)
class GetPostingInput:
    id: str = ''


setattr(GetPostingInput, '__module__', 'dex_connectors.lever.models')


# Posting contains selected non-content fields of a Lever job posting.
@dataclass(frozen=True, slots=True)
class Posting:
    # ID is the posting UID.
    id: str = ''
    # Title is the job posting's text title.
    title: str = ''
    # State is Lever's current posting state.
    state: str = ''


setattr(Posting, '__module__', 'dex_connectors.lever.models')


# ListPostingsInput filters postings by state; blank includes all accessible states.
@dataclass(frozen=True, slots=True)
class ListPostingsInput:
    state: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListPostingsInput, '__module__', 'dex_connectors.lever.models')


# PostingsPage contains selected posting fields from one list response.
@dataclass(frozen=True, slots=True)
class PostingsPage:
    postings: tuple[Posting, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'postings', _replace_nil_slices(self.postings, 1))


PostingsPage.__annotations__['postings'] = tuple[Posting, ...] | None
PostingsPage.__dataclass_fields__['postings'].type = tuple[Posting, ...] | None
setattr(PostingsPage, '__module__', 'dex_connectors.lever.models')


# GetNoteInput identifies a note on one opportunity.
@dataclass(frozen=True, slots=True)
class GetNoteInput:
    # OpportunityID is the candidate opportunity UID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})
    # NoteID is the note UID.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})


setattr(GetNoteInput, '__module__', 'dex_connectors.lever.models')


# NoteSummary contains note metadata without candidate note content.
@dataclass(frozen=True, slots=True)
class NoteSummary:
    # ID is the Lever note UID.
    id: str = ''
    # CreatedAt is Lever's creation time in Unix milliseconds.
    created_at: int = _dataclass_field(default=0, metadata={'dex_json_name': 'createdAt'})
    # CommentCount counts comments without exposing their text.
    comment_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'commentCount'})


setattr(NoteSummary, '__module__', 'dex_connectors.lever.models')


# ListNotesInput identifies an opportunity whose notes should be listed.
@dataclass(frozen=True, slots=True)
class ListNotesInput:
    # OpportunityID is the candidate opportunity UID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})


setattr(ListNotesInput, '__module__', 'dex_connectors.lever.models')


# NotesPage contains note metadata from one opportunity.
@dataclass(frozen=True, slots=True)
class NotesPage:
    # Notes contains metadata for each visible note.
    notes: tuple[NoteSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'notes', _replace_nil_slices(self.notes, 1))


NotesPage.__annotations__['notes'] = tuple[NoteSummary, ...] | None
NotesPage.__dataclass_fields__['notes'].type = tuple[NoteSummary, ...] | None
setattr(NotesPage, '__module__', 'dex_connectors.lever.models')


# GetInterviewInput identifies one interview.
@dataclass(frozen=True, slots=True)
class GetInterviewInput:
    # OpportunityID is the candidate opportunity UID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})
    # InterviewID is the interview UID.
    interview_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewId'})


setattr(GetInterviewInput, '__module__', 'dex_connectors.lever.models')


# InterviewSummary contains non-content scheduling metadata.
@dataclass(frozen=True, slots=True)
class InterviewSummary:
    # ID is the Lever interview UID.
    id: str = ''
    # PanelID is the associated panel UID.
    panel_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'panelId'})
    # Date is the scheduled time in Unix milliseconds.
    date: int = 0
    # DurationMinutes is the scheduled length in minutes.
    duration_minutes: int = _dataclass_field(default=0, metadata={'dex_json_name': 'durationMinutes'})


setattr(InterviewSummary, '__module__', 'dex_connectors.lever.models')


# ListInterviewsInput identifies an opportunity.
@dataclass(frozen=True, slots=True)
class ListInterviewsInput:
    # OpportunityID is the candidate opportunity UID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})


setattr(ListInterviewsInput, '__module__', 'dex_connectors.lever.models')


# InterviewsPage contains one opportunity's visible interviews.
@dataclass(frozen=True, slots=True)
class InterviewsPage:
    # Interviews contains schedule metadata without candidate details.
    interviews: tuple[InterviewSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'interviews', _replace_nil_slices(self.interviews, 1))


InterviewsPage.__annotations__['interviews'] = tuple[InterviewSummary, ...] | None
InterviewsPage.__dataclass_fields__['interviews'].type = tuple[InterviewSummary, ...] | None
setattr(InterviewsPage, '__module__', 'dex_connectors.lever.models')


# GetUserInput identifies one Lever user.
@dataclass(frozen=True, slots=True)
class GetUserInput:
    # ID is the Lever user UID.
    id: str = ''


setattr(GetUserInput, '__module__', 'dex_connectors.lever.models')


# UserSummary contains a Lever user's role and activation state without contact details.
@dataclass(frozen=True, slots=True)
class UserSummary:
    # ID is the Lever user UID.
    id: str = ''
    # AccessRole is Lever's role name or custom role ID.
    access_role: str = _dataclass_field(default='', metadata={'dex_json_name': 'accessRole'})
    # Active reports whether the user may log in.
    active: bool = False


setattr(UserSummary, '__module__', 'dex_connectors.lever.models')


# ListUsersInput filters Lever users.
@dataclass(frozen=True, slots=True)
class ListUsersInput:
    # Email exactly matches a Lever user's canonical email; blank includes all users.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # IncludeDeactivated includes inactive users when true.
    include_deactivated: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'includeDeactivated'})


setattr(ListUsersInput, '__module__', 'dex_connectors.lever.models')


# UsersPage contains selected metadata for visible Lever users.
@dataclass(frozen=True, slots=True)
class UsersPage:
    # Users contains roles and activation states.
    users: tuple[UserSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'users', _replace_nil_slices(self.users, 1))


UsersPage.__annotations__['users'] = tuple[UserSummary, ...] | None
UsersPage.__dataclass_fields__['users'].type = tuple[UserSummary, ...] | None
setattr(UsersPage, '__module__', 'dex_connectors.lever.models')
