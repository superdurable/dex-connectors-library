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


# UpdateOpportunityStageInput selects the opportunity and absolute next stage.
@dataclass(frozen=True, slots=True)
class UpdateOpportunityStageInput:
    # OpportunityID is the opportunity UID from Lever Opportunities or listOpportunities.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})
    # StageID is a stage UID from Lever Settings > Pipeline and archive reasons.
    stage_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'stageId'})


setattr(UpdateOpportunityStageInput, '__module__', 'dex_connectors.lever.models')


# SetOpportunityArchiveStateInput chooses the opportunity and its absolute archive reason.
@dataclass(frozen=True, slots=True)
class SetOpportunityArchiveStateInput:
    # OpportunityID is the opportunity UID from Lever Opportunities or listOpportunities.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})
    # ReasonID is an archive reason UID; blank unarchives the opportunity.
    reason_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'reasonId'})


setattr(SetOpportunityArchiveStateInput, '__module__', 'dex_connectors.lever.models')


# OpportunityArchiveState is the provider-confirmed archive state.
@dataclass(frozen=True, slots=True)
class OpportunityArchiveState:
    # OpportunityID is the Lever opportunity UID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})
    # Archived reports whether Lever has archived the opportunity.
    archived: bool = False
    # ReasonID is blank for an active opportunity.
    reason_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'reasonId'})


setattr(OpportunityArchiveState, '__module__', 'dex_connectors.lever.models')


# CreateOpportunityInput names a candidate and the Lever user performing the create.
@dataclass(frozen=True, slots=True)
class CreateOpportunityInput:
    # PerformAsUserID is a Lever user UID selected in Settings > Users.
    perform_as_user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'performAsUserId'})
    # Name is the candidate's full display name.
    name: str = ''
    # Email is the candidate's email address used by Lever to deduplicate contacts.
    email: str = ''


setattr(CreateOpportunityInput, '__module__', 'dex_connectors.lever.models')


# CreatedOpportunity identifies the confirmed new opportunity.
@dataclass(frozen=True, slots=True)
class CreatedOpportunity:
    # ID is the provider-assigned opportunity UID.
    id: str = ''


setattr(CreatedOpportunity, '__module__', 'dex_connectors.lever.models')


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


# CreatePostingInput supplies the required draft posting title, categories, and actor.
@dataclass(frozen=True, slots=True)
class CreatePostingInput:
    perform_as_user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'performAsUserId'})
    title: str = ''
    team: str = ''
    department: str = ''
    location: str = ''


setattr(CreatePostingInput, '__module__', 'dex_connectors.lever.models')


# UpdatePostingInput supplies absolute title and state values for one posting.
@dataclass(frozen=True, slots=True)
class UpdatePostingInput:
    id: str = ''
    perform_as_user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'performAsUserId'})
    title: str = ''
    state: str = ''


setattr(UpdatePostingInput, '__module__', 'dex_connectors.lever.models')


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


# CreateNoteInput supplies text for a new note on one opportunity.
@dataclass(frozen=True, slots=True)
class CreateNoteInput:
    # OpportunityID is the candidate opportunity UID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})
    # Value is the required note text.
    value: str = ''


setattr(CreateNoteInput, '__module__', 'dex_connectors.lever.models')


# NoteIdentity identifies a note confirmed by Lever.
@dataclass(frozen=True, slots=True)
class NoteIdentity:
    # ID is the Lever note UID.
    id: str = ''


setattr(NoteIdentity, '__module__', 'dex_connectors.lever.models')


# UpdateNoteInput replaces all comments of one API-created note.
@dataclass(frozen=True, slots=True)
class UpdateNoteInput:
    # OpportunityID is the candidate opportunity UID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})
    # NoteID is the UID of a note created through the API.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})
    # Values contains every replacement comment, in order.
    values: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'values', _replace_nil_slices(self.values, 1))


UpdateNoteInput.__annotations__['values'] = tuple[str, ...] | None
UpdateNoteInput.__dataclass_fields__['values'].type = tuple[str, ...] | None
setattr(UpdateNoteInput, '__module__', 'dex_connectors.lever.models')


# DeleteNoteInput identifies an API-created note to delete.
@dataclass(frozen=True, slots=True)
class DeleteNoteInput:
    # OpportunityID is the candidate opportunity UID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})
    # NoteID is the UID of a note created through the API.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})


setattr(DeleteNoteInput, '__module__', 'dex_connectors.lever.models')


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


# CreateInterviewInput schedules an interview on an externally managed panel.
@dataclass(frozen=True, slots=True)
class CreateInterviewInput:
    # OpportunityID is the candidate opportunity UID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})
    # PerformAsUserID is the acting Lever user UID.
    perform_as_user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'performAsUserId'})
    # PanelID is an externally managed panel UID.
    panel_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'panelId'})
    # InterviewerIDs is a nonempty list of Lever user UIDs.
    interviewer_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'interviewerIds'})
    # Date is the interview time in Unix milliseconds.
    date: int = 0
    # DurationMinutes is the positive interview length in minutes.
    duration_minutes: int = _dataclass_field(default=0, metadata={'dex_json_name': 'durationMinutes'})
    # Subject is an optional calendar subject.
    subject: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Note is optional interviewer guidance.
    note: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Location is an optional room or phone location.
    location: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'interviewer_ids', _replace_nil_slices(self.interviewer_ids, 1))


CreateInterviewInput.__annotations__['interviewer_ids'] = tuple[str, ...] | None
CreateInterviewInput.__dataclass_fields__['interviewer_ids'].type = tuple[str, ...] | None
setattr(CreateInterviewInput, '__module__', 'dex_connectors.lever.models')


# UpdateInterviewInput completely replaces an externally managed interview.
@dataclass(frozen=True, slots=True)
class UpdateInterviewInput:
    # OpportunityID is the candidate opportunity UID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})
    # InterviewID is the interview UID.
    interview_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewId'})
    # PerformAsUserID is the acting Lever user UID.
    perform_as_user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'performAsUserId'})
    # PanelID is an externally managed panel UID.
    panel_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'panelId'})
    # InterviewerIDs is a nonempty list of Lever user UIDs.
    interviewer_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'interviewerIds'})
    # Date is the interview time in Unix milliseconds.
    date: int = 0
    # DurationMinutes is the positive interview length in minutes.
    duration_minutes: int = _dataclass_field(default=0, metadata={'dex_json_name': 'durationMinutes'})
    # Subject is an optional calendar subject; blank clears it.
    subject: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Note is optional interviewer guidance; blank clears it.
    note: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Location is an optional room or phone location; blank clears it.
    location: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'interviewer_ids', _replace_nil_slices(self.interviewer_ids, 1))


UpdateInterviewInput.__annotations__['interviewer_ids'] = tuple[str, ...] | None
UpdateInterviewInput.__dataclass_fields__['interviewer_ids'].type = tuple[str, ...] | None
setattr(UpdateInterviewInput, '__module__', 'dex_connectors.lever.models')


# DeleteInterviewInput identifies an externally managed interview to delete.
@dataclass(frozen=True, slots=True)
class DeleteInterviewInput:
    # OpportunityID is the candidate opportunity UID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})
    # InterviewID is the interview UID.
    interview_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewId'})
    # PerformAsUserID is the acting Lever user UID.
    perform_as_user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'performAsUserId'})


setattr(DeleteInterviewInput, '__module__', 'dex_connectors.lever.models')


# InterviewIdentity identifies a deleted interview.
@dataclass(frozen=True, slots=True)
class InterviewIdentity:
    # ID is the Lever interview UID.
    id: str = ''


setattr(InterviewIdentity, '__module__', 'dex_connectors.lever.models')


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


# CreateUserInput supplies the required name, email, and explicit access role.
@dataclass(frozen=True, slots=True)
class CreateUserInput:
    # Name is the new user's preferred name.
    name: str = ''
    # Email is the new user's email address.
    email: str = ''
    # AccessRole is the Lever role name or custom role ID.
    access_role: str = _dataclass_field(default='', metadata={'dex_json_name': 'accessRole'})


setattr(CreateUserInput, '__module__', 'dex_connectors.lever.models')


# UpdateUserInput replaces the supplied user profile fields.
@dataclass(frozen=True, slots=True)
class UpdateUserInput:
    # ID is the Lever user UID.
    id: str = ''
    # Name is the user's preferred name.
    name: str = ''
    # Email is the user's email address.
    email: str = ''
    # AccessRole is the Lever role name or custom role ID.
    access_role: str = _dataclass_field(default='', metadata={'dex_json_name': 'accessRole'})
    # ExternalDirectoryID is an optional HR directory ID; blank clears it.
    external_directory_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalDirectoryId', 'dex_json_omit_default': True})
    # JobTitle is optional; blank clears it.
    job_title: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobTitle', 'dex_json_omit_default': True})
    # ManagerID is an optional Lever user UID; blank clears it.
    manager_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'managerId', 'dex_json_omit_default': True})
    # LinkedContactIDs is the complete set of linked Lever contact UIDs.
    linked_contact_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'linkedContactIds', 'dex_json_omit_default': True})


setattr(UpdateUserInput, '__module__', 'dex_connectors.lever.models')


# SetUserActivationInput identifies one Lever user to deactivate or reactivate.
@dataclass(frozen=True, slots=True)
class SetUserActivationInput:
    # ID is the Lever user UID.
    id: str = ''


setattr(SetUserActivationInput, '__module__', 'dex_connectors.lever.models')
