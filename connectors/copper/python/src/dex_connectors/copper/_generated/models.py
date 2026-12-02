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


# CreateCompanyInput supplies the new company's name and unique email domain.
@dataclass(frozen=True, slots=True)
class CreateCompanyInput:
    # Name is the required display name.
    name: str = ''
    # EmailDomain is required to check a previous send by a unique provider field.
    email_domain: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailDomain'})


setattr(CreateCompanyInput, '__module__', 'dex_connectors.copper.models')


# CompanyMetadata contains the public identity and details of a Copper company.
@dataclass(frozen=True, slots=True)
class CompanyMetadata:
    # ID is the stable numeric company ID.
    id: int = 0
    # Name is the company's display name.
    name: str = ''
    # EmailDomain is the account-unique email domain, when returned.
    email_domain: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailDomain', 'dex_json_omit_default': True})
    # Details are the optional notes.
    details: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CompanyMetadata, '__module__', 'dex_connectors.copper.models')


# GetCompanyInput identifies a company by positive numeric ID.
@dataclass(frozen=True, slots=True)
class GetCompanyInput:
    # CompanyID is a positive decimal Copper company ID.
    company_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'companyId'})


setattr(GetCompanyInput, '__module__', 'dex_connectors.copper.models')


# ListCompaniesInput selects one Copper search page with optional filters.
@dataclass(frozen=True, slots=True)
class ListCompaniesInput:
    # PageNumber starts at one; zero uses Copper's first page.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber', 'dex_json_omit_default': True})
    # PageSize is 1 through 200; zero uses Copper's default of 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Name optionally matches a full company name.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # EmailDomain optionally matches a company's unique email domain.
    email_domain: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailDomain', 'dex_json_omit_default': True})


setattr(ListCompaniesInput, '__module__', 'dex_connectors.copper.models')


# CompaniesPage contains one returned page of company summaries.
@dataclass(frozen=True, slots=True)
class CompaniesPage:
    # Companies are the records returned by Copper for this page.
    companies: tuple[CompanyMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'companies', _replace_nil_slices(self.companies, 1))


CompaniesPage.__annotations__['companies'] = tuple[CompanyMetadata, ...] | None
CompaniesPage.__dataclass_fields__['companies'].type = tuple[CompanyMetadata, ...] | None
setattr(CompaniesPage, '__module__', 'dex_connectors.copper.models')


# UpdateCompanyInput changes the named fields of one company.
@dataclass(frozen=True, slots=True)
class UpdateCompanyInput:
    # CompanyID is a positive numeric ID.
    company_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'companyId'})
    # Name replaces the display name.
    name: str = ''
    # Details replaces the notes; blank clears them.
    details: str = ''


setattr(UpdateCompanyInput, '__module__', 'dex_connectors.copper.models')


# DeleteCompanyInput identifies the company to remove permanently.
@dataclass(frozen=True, slots=True)
class DeleteCompanyInput:
    # CompanyID is a positive decimal Copper company ID.
    company_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'companyId'})


setattr(DeleteCompanyInput, '__module__', 'dex_connectors.copper.models')


# DeleteCompanyOutput confirms a deleted company ID.
@dataclass(frozen=True, slots=True)
class DeleteCompanyOutput:
    # ID is the deleted numeric ID.
    id: int = 0
    # Deleted is true when Copper confirms deletion.
    deleted: bool = False


setattr(DeleteCompanyOutput, '__module__', 'dex_connectors.copper.models')


# CreatePersonInput supplies the new person's name and work email.
@dataclass(frozen=True, slots=True)
class CreatePersonInput:
    # Name is the required display name.
    name: str = ''
    # Email is a required work email used to check a previous send.
    email: str = ''


setattr(CreatePersonInput, '__module__', 'dex_connectors.copper.models')


# PersonMetadata contains the public identity and details of a Copper person.
@dataclass(frozen=True, slots=True)
class PersonMetadata:
    # ID is the stable numeric person ID.
    id: int = 0
    # Name is the person's display name.
    name: str = ''
    # Email is the first work email, when returned.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Details are the optional notes.
    details: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(PersonMetadata, '__module__', 'dex_connectors.copper.models')


# GetPersonInput identifies a person by positive numeric ID.
@dataclass(frozen=True, slots=True)
class GetPersonInput:
    # PersonID is a positive decimal Copper person ID.
    person_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'personId'})


setattr(GetPersonInput, '__module__', 'dex_connectors.copper.models')


# ListPeopleInput selects one Copper search page with optional filters.
@dataclass(frozen=True, slots=True)
class ListPeopleInput:
    # PageNumber starts at one; zero uses Copper's first page.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber', 'dex_json_omit_default': True})
    # PageSize is 1 through 200; zero uses Copper's default of 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Name optionally matches a full person name.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Email optionally matches a work email address.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListPeopleInput, '__module__', 'dex_connectors.copper.models')


# PeoplePage contains one returned page of person summaries.
@dataclass(frozen=True, slots=True)
class PeoplePage:
    # People are the records returned by Copper for this page.
    people: tuple[PersonMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'people', _replace_nil_slices(self.people, 1))


PeoplePage.__annotations__['people'] = tuple[PersonMetadata, ...] | None
PeoplePage.__dataclass_fields__['people'].type = tuple[PersonMetadata, ...] | None
setattr(PeoplePage, '__module__', 'dex_connectors.copper.models')


# UpdatePersonInput changes the named fields of one person.
@dataclass(frozen=True, slots=True)
class UpdatePersonInput:
    # PersonID is a positive numeric ID.
    person_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'personId'})
    # Name replaces the display name.
    name: str = ''
    # Details replaces the notes; blank clears them.
    details: str = ''


setattr(UpdatePersonInput, '__module__', 'dex_connectors.copper.models')


# DeletePersonInput identifies the person to remove permanently.
@dataclass(frozen=True, slots=True)
class DeletePersonInput:
    # PersonID is a positive decimal Copper person ID.
    person_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'personId'})


setattr(DeletePersonInput, '__module__', 'dex_connectors.copper.models')


# DeletePersonOutput confirms a deleted person ID.
@dataclass(frozen=True, slots=True)
class DeletePersonOutput:
    # ID is the deleted numeric ID.
    id: int = 0
    # Deleted is true when Copper confirms deletion.
    deleted: bool = False


setattr(DeletePersonOutput, '__module__', 'dex_connectors.copper.models')


# ListCustomerSourcesInput requests the sources visible to this Copper user.
@dataclass(frozen=True, slots=True)
class ListCustomerSourcesInput:
    pass


setattr(ListCustomerSourcesInput, '__module__', 'dex_connectors.copper.models')


# CustomerSourceMetadata identifies one configured lead or opportunity source.
@dataclass(frozen=True, slots=True)
class CustomerSourceMetadata:
    # ID is Copper's stable numeric source identifier.
    id: int = 0
    # Name is the source label shown in Copper.
    name: str = ''


setattr(CustomerSourceMetadata, '__module__', 'dex_connectors.copper.models')


# CustomerSourcesList contains the visible source identifiers and names.
@dataclass(frozen=True, slots=True)
class CustomerSourcesList:
    # Sources contains only IDs and labels.
    sources: tuple[CustomerSourceMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'sources', _replace_nil_slices(self.sources, 1))


CustomerSourcesList.__annotations__['sources'] = tuple[CustomerSourceMetadata, ...] | None
CustomerSourcesList.__dataclass_fields__['sources'].type = tuple[CustomerSourceMetadata, ...] | None
setattr(CustomerSourcesList, '__module__', 'dex_connectors.copper.models')


# ListLeadStatusesInput selects lead statuses visible to the connected Copper user.
@dataclass(frozen=True, slots=True)
class ListLeadStatusesInput:
    pass


setattr(ListLeadStatusesInput, '__module__', 'dex_connectors.copper.models')


# LeadStatusMetadata identifies one Copper lead status without private fields.
@dataclass(frozen=True, slots=True)
class LeadStatusMetadata:
    # ID is the stable Copper status identifier.
    id: int = 0
    # Name is the status display name.
    name: str = ''


setattr(LeadStatusMetadata, '__module__', 'dex_connectors.copper.models')


# LeadStatusesList contains visible lead status identities.
@dataclass(frozen=True, slots=True)
class LeadStatusesList:
    # Statuses contains only IDs and names.
    statuses: tuple[LeadStatusMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'statuses', _replace_nil_slices(self.statuses, 1))


LeadStatusesList.__annotations__['statuses'] = tuple[LeadStatusMetadata, ...] | None
LeadStatusesList.__dataclass_fields__['statuses'].type = tuple[LeadStatusMetadata, ...] | None
setattr(LeadStatusesList, '__module__', 'dex_connectors.copper.models')


# ListUsersInput selects one Copper users page.
@dataclass(frozen=True, slots=True)
class ListUsersInput:
    # PageNumber starts at one; zero uses Copper's first page.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber', 'dex_json_omit_default': True})
    # PageSize is 1 through 200; zero uses Copper's default of 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListUsersInput, '__module__', 'dex_connectors.copper.models')


# UserMetadata contains the public identity and email of one Copper user.
@dataclass(frozen=True, slots=True)
class UserMetadata:
    # ID is the stable Copper user identifier.
    id: int = 0
    # Name is the user's display name.
    name: str = ''
    # Email is the user's account email.
    email: str = ''


setattr(UserMetadata, '__module__', 'dex_connectors.copper.models')


# UsersPage contains one returned page of user summaries.
@dataclass(frozen=True, slots=True)
class UsersPage:
    # Users are the records returned by Copper for this page.
    users: tuple[UserMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'users', _replace_nil_slices(self.users, 1))


UsersPage.__annotations__['users'] = tuple[UserMetadata, ...] | None
UsersPage.__dataclass_fields__['users'].type = tuple[UserMetadata, ...] | None
setattr(UsersPage, '__module__', 'dex_connectors.copper.models')


# CreateTaskInput supplies the new task's name.
@dataclass(frozen=True, slots=True)
class CreateTaskInput:
    # Name is the required display name.
    name: str = ''


setattr(CreateTaskInput, '__module__', 'dex_connectors.copper.models')


# TaskMetadata contains the public identity and status of one Copper task.
@dataclass(frozen=True, slots=True)
class TaskMetadata:
    # ID is the stable Copper task identifier.
    id: int = 0
    # Name is the task display name.
    name: str = ''
    # Status is the current task status.
    status: str = ''


setattr(TaskMetadata, '__module__', 'dex_connectors.copper.models')


# ListTasksInput selects one Copper search page with optional filters.
@dataclass(frozen=True, slots=True)
class ListTasksInput:
    # PageNumber starts at one; zero uses Copper's first page.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber', 'dex_json_omit_default': True})
    # PageSize is 1 through 200; zero uses Copper's default of 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Status optionally selects Open or Completed tasks.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListTasksInput, '__module__', 'dex_connectors.copper.models')


# TasksPage contains one returned page of task summaries.
@dataclass(frozen=True, slots=True)
class TasksPage:
    # Tasks are the records returned by Copper for this page.
    tasks: tuple[TaskMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tasks', _replace_nil_slices(self.tasks, 1))


TasksPage.__annotations__['tasks'] = tuple[TaskMetadata, ...] | None
TasksPage.__dataclass_fields__['tasks'].type = tuple[TaskMetadata, ...] | None
setattr(TasksPage, '__module__', 'dex_connectors.copper.models')


# UpdateTaskInput changes the named fields of one task.
@dataclass(frozen=True, slots=True)
class UpdateTaskInput:
    # TaskID is a positive numeric ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})
    # Name replaces the display name.
    name: str = ''
    # Details replaces the notes; blank clears them.
    details: str = ''


setattr(UpdateTaskInput, '__module__', 'dex_connectors.copper.models')


# DeleteTaskInput identifies the task to remove permanently.
@dataclass(frozen=True, slots=True)
class DeleteTaskInput:
    # TaskID is a positive decimal Copper task ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})


setattr(DeleteTaskInput, '__module__', 'dex_connectors.copper.models')


# DeleteTaskOutput confirms a deleted task ID.
@dataclass(frozen=True, slots=True)
class DeleteTaskOutput:
    # ID is the deleted numeric ID.
    id: int = 0
    # Deleted is true when Copper confirms deletion.
    deleted: bool = False


setattr(DeleteTaskOutput, '__module__', 'dex_connectors.copper.models')


# GetTaskInput identifies one task by Copper ID.
@dataclass(frozen=True, slots=True)
class GetTaskInput:
    # TaskID is a positive decimal identifier.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})


setattr(GetTaskInput, '__module__', 'dex_connectors.copper.models')


# CreateProjectInput supplies the new project's name.
@dataclass(frozen=True, slots=True)
class CreateProjectInput:
    # Name is the required display name.
    name: str = ''


setattr(CreateProjectInput, '__module__', 'dex_connectors.copper.models')


# ProjectMetadata contains the public identity and status of one Copper project.
@dataclass(frozen=True, slots=True)
class ProjectMetadata:
    # ID is the stable Copper project identifier.
    id: int = 0
    # Name is the project display name.
    name: str = ''
    # Status is the current project status.
    status: str = ''


setattr(ProjectMetadata, '__module__', 'dex_connectors.copper.models')


# ListProjectsInput selects one Copper search page with optional filters.
@dataclass(frozen=True, slots=True)
class ListProjectsInput:
    # PageNumber starts at one; zero uses Copper's first page.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber', 'dex_json_omit_default': True})
    # PageSize is 1 through 200; zero uses Copper's default of 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Name optionally matches a full project name.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListProjectsInput, '__module__', 'dex_connectors.copper.models')


# ProjectsPage contains one returned page of project summaries.
@dataclass(frozen=True, slots=True)
class ProjectsPage:
    # Projects are the records returned by Copper for this page.
    projects: tuple[ProjectMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'projects', _replace_nil_slices(self.projects, 1))


ProjectsPage.__annotations__['projects'] = tuple[ProjectMetadata, ...] | None
ProjectsPage.__dataclass_fields__['projects'].type = tuple[ProjectMetadata, ...] | None
setattr(ProjectsPage, '__module__', 'dex_connectors.copper.models')


# UpdateProjectInput changes the named fields of one project.
@dataclass(frozen=True, slots=True)
class UpdateProjectInput:
    # ProjectID is a positive numeric ID.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Name replaces the display name.
    name: str = ''
    # Details replaces the notes; blank clears them.
    details: str = ''


setattr(UpdateProjectInput, '__module__', 'dex_connectors.copper.models')


# DeleteProjectInput identifies the project to remove permanently.
@dataclass(frozen=True, slots=True)
class DeleteProjectInput:
    # ProjectID is a positive decimal Copper project ID.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})


setattr(DeleteProjectInput, '__module__', 'dex_connectors.copper.models')


# DeleteProjectOutput confirms a deleted project ID.
@dataclass(frozen=True, slots=True)
class DeleteProjectOutput:
    # ID is the deleted numeric ID.
    id: int = 0
    # Deleted is true when Copper confirms deletion.
    deleted: bool = False


setattr(DeleteProjectOutput, '__module__', 'dex_connectors.copper.models')


# GetProjectInput identifies one project by Copper ID.
@dataclass(frozen=True, slots=True)
class GetProjectInput:
    # ProjectID is a positive decimal identifier.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})


setattr(GetProjectInput, '__module__', 'dex_connectors.copper.models')


# CreateOpportunityInput supplies the new opportunity's name.
@dataclass(frozen=True, slots=True)
class CreateOpportunityInput:
    # Name is the required display name.
    name: str = ''


setattr(CreateOpportunityInput, '__module__', 'dex_connectors.copper.models')


# OpportunityMetadata contains the public identity and status of one Copper opportunity.
@dataclass(frozen=True, slots=True)
class OpportunityMetadata:
    # ID is the stable Copper opportunity identifier.
    id: int = 0
    # Name is the opportunity display name.
    name: str = ''
    # Status is the current opportunity status.
    status: str = ''


setattr(OpportunityMetadata, '__module__', 'dex_connectors.copper.models')


# ListOpportunitiesInput selects one Copper search page with optional filters.
@dataclass(frozen=True, slots=True)
class ListOpportunitiesInput:
    # PageNumber starts at one; zero uses Copper's first page.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber', 'dex_json_omit_default': True})
    # PageSize is 1 through 200; zero uses Copper's default of 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Name optionally matches a full opportunity name.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListOpportunitiesInput, '__module__', 'dex_connectors.copper.models')


# OpportunitiesPage contains one returned page of opportunity summaries.
@dataclass(frozen=True, slots=True)
class OpportunitiesPage:
    # Opportunities are the records returned by Copper for this page.
    opportunities: tuple[OpportunityMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'opportunities', _replace_nil_slices(self.opportunities, 1))


OpportunitiesPage.__annotations__['opportunities'] = tuple[OpportunityMetadata, ...] | None
OpportunitiesPage.__dataclass_fields__['opportunities'].type = tuple[OpportunityMetadata, ...] | None
setattr(OpportunitiesPage, '__module__', 'dex_connectors.copper.models')


# UpdateOpportunityInput changes the named fields of one opportunity.
@dataclass(frozen=True, slots=True)
class UpdateOpportunityInput:
    # OpportunityID is a positive numeric ID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})
    # Name replaces the display name.
    name: str = ''
    # Details replaces the notes; blank clears them.
    details: str = ''


setattr(UpdateOpportunityInput, '__module__', 'dex_connectors.copper.models')


# DeleteOpportunityInput identifies the opportunity to remove permanently.
@dataclass(frozen=True, slots=True)
class DeleteOpportunityInput:
    # OpportunityID is a positive decimal Copper opportunity ID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})


setattr(DeleteOpportunityInput, '__module__', 'dex_connectors.copper.models')


# DeleteOpportunityOutput confirms a deleted opportunity ID.
@dataclass(frozen=True, slots=True)
class DeleteOpportunityOutput:
    # ID is the deleted numeric ID.
    id: int = 0
    # Deleted is true when Copper confirms deletion.
    deleted: bool = False


setattr(DeleteOpportunityOutput, '__module__', 'dex_connectors.copper.models')


# GetOpportunityInput identifies one opportunity by Copper ID.
@dataclass(frozen=True, slots=True)
class GetOpportunityInput:
    # OpportunityID is a positive decimal identifier.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})


setattr(GetOpportunityInput, '__module__', 'dex_connectors.copper.models')


# CreateLeadInput supplies the new lead's name and email for read-back.
@dataclass(frozen=True, slots=True)
class CreateLeadInput:
    # Name is the required display name.
    name: str = ''
    # Email is required to search for a possibly created lead after an unknown outcome.
    email: str = ''


setattr(CreateLeadInput, '__module__', 'dex_connectors.copper.models')


# LeadMetadata contains the lead's ID, name, status, and company name.
@dataclass(frozen=True, slots=True)
class LeadMetadata:
    # ID is the stable Copper lead identifier.
    id: int = 0
    # Name is the lead display name.
    name: str = ''
    # Status is the current lead status name.
    status: str = ''
    # CompanyName is the associated company name when available.
    company_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'companyName'})


setattr(LeadMetadata, '__module__', 'dex_connectors.copper.models')


# ListLeadsInput selects one Copper search page with optional filters.
@dataclass(frozen=True, slots=True)
class ListLeadsInput:
    # PageNumber starts at one; zero uses Copper's first page.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber', 'dex_json_omit_default': True})
    # PageSize is 1 through 200; zero uses Copper's default of 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Name optionally matches a full lead name.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Email optionally matches a lead's full email address.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListLeadsInput, '__module__', 'dex_connectors.copper.models')


# LeadsPage contains one returned page of lead summaries.
@dataclass(frozen=True, slots=True)
class LeadsPage:
    # Leads are the records returned by Copper for this page.
    leads: tuple[LeadMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'leads', _replace_nil_slices(self.leads, 1))


LeadsPage.__annotations__['leads'] = tuple[LeadMetadata, ...] | None
LeadsPage.__dataclass_fields__['leads'].type = tuple[LeadMetadata, ...] | None
setattr(LeadsPage, '__module__', 'dex_connectors.copper.models')


# UpdateLeadInput changes the named fields of one lead.
@dataclass(frozen=True, slots=True)
class UpdateLeadInput:
    # LeadID is a positive numeric ID.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Name replaces the display name.
    name: str = ''
    # Details replaces the notes; blank clears them.
    details: str = ''


setattr(UpdateLeadInput, '__module__', 'dex_connectors.copper.models')


# DeleteLeadInput identifies the lead to remove permanently.
@dataclass(frozen=True, slots=True)
class DeleteLeadInput:
    # LeadID is a positive decimal Copper lead ID.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})


setattr(DeleteLeadInput, '__module__', 'dex_connectors.copper.models')


# DeleteLeadOutput confirms a deleted lead ID.
@dataclass(frozen=True, slots=True)
class DeleteLeadOutput:
    # ID is the deleted numeric ID.
    id: int = 0
    # Deleted is true when Copper confirms deletion.
    deleted: bool = False


setattr(DeleteLeadOutput, '__module__', 'dex_connectors.copper.models')


# GetLeadInput selects a Copper lead by its numeric ID.
@dataclass(frozen=True, slots=True)
class GetLeadInput:
    # LeadID is the numeric ID shown on a Copper lead and returned by its API.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})


setattr(GetLeadInput, '__module__', 'dex_connectors.copper.models')
