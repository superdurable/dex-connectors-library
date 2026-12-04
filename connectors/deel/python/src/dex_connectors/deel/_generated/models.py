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


# GetContractInput selects a contract by its non-secret Deel ID.
@dataclass(frozen=True, slots=True)
class GetContractInput:
    # ContractID is the ID shown in Deel Contracts or returned by the API.
    contract_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contractId'})


setattr(GetContractInput, '__module__', 'dex_connectors.deel.models')


# ContractStatus excludes worker, client, and compensation details.
@dataclass(frozen=True, slots=True)
class ContractStatus:
    # ID is the Deel contract ID.
    id: str = ''
    # Type is Deel's contract type such as ongoing_time_based.
    type: str = ''
    # Status is the contract workflow state such as in_progress.
    status: str = ''


setattr(ContractStatus, '__module__', 'dex_connectors.deel.models')


# ListContractsInput selects one page of visible contracts.
@dataclass(frozen=True, slots=True)
class ListContractsInput:
    # AfterCursor is the previous page's opaque cursor; blank starts at the first page.
    after_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'afterCursor', 'dex_json_omit_default': True})
    # Limit is 1 through 100; zero uses Deel's default of 50.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListContractsInput, '__module__', 'dex_connectors.deel.models')


# ContractPage contains contract identities and workflow states without personal details.
@dataclass(frozen=True, slots=True)
class ContractPage:
    # Contracts is the current page, possibly empty.
    contracts: tuple[ContractStatus, ...] = ()
    # NextCursor is blank when Deel returns no continuation.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'contracts', _replace_nil_slices(self.contracts, 1))


ContractPage.__annotations__['contracts'] = tuple[ContractStatus, ...] | None
ContractPage.__dataclass_fields__['contracts'].type = tuple[ContractStatus, ...] | None
setattr(ContractPage, '__module__', 'dex_connectors.deel.models')


# ListContractTasksInput selects tasks for one contract.
@dataclass(frozen=True, slots=True)
class ListContractTasksInput:
    # ContractID is the non-secret contract ID from Deel Contracts.
    contract_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contractId'})


setattr(ListContractTasksInput, '__module__', 'dex_connectors.deel.models')


# ContractTask is a task identity and workflow status without amounts or attachments.
@dataclass(frozen=True, slots=True)
class ContractTask:
    # ID is the task's opaque provider ID.
    id: str = ''
    # Status is the provider's task workflow status.
    status: str = ''


setattr(ContractTask, '__module__', 'dex_connectors.deel.models')


# ContractTaskList is the list of tasks for one contract.
@dataclass(frozen=True, slots=True)
class ContractTaskList:
    # Tasks excludes amounts, descriptions, and attachments.
    tasks: tuple[ContractTask, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tasks', _replace_nil_slices(self.tasks, 1))


ContractTaskList.__annotations__['tasks'] = tuple[ContractTask, ...] | None
ContractTaskList.__dataclass_fields__['tasks'].type = tuple[ContractTask, ...] | None
setattr(ContractTaskList, '__module__', 'dex_connectors.deel.models')


# ListContractAmendmentsInput selects one page of a contract's amendments.
@dataclass(frozen=True, slots=True)
class ListContractAmendmentsInput:
    # ContractID is the contract ID from Deel Contracts.
    contract_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contractId'})
    # Cursor is the previous page's opaque cursor; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is 1 through 100; zero uses Deel's default of 20.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListContractAmendmentsInput, '__module__', 'dex_connectors.deel.models')


# ContractAmendment is an amendment identity and workflow state without compensation details.
@dataclass(frozen=True, slots=True)
class ContractAmendment:
    # ID is the amendment's provider ID.
    id: str = ''
    # Status is the amendment workflow status.
    status: str = ''
    # SignStatus is the signature workflow status.
    sign_status: str = _dataclass_field(default='', metadata={'dex_json_name': 'signStatus'})


setattr(ContractAmendment, '__module__', 'dex_connectors.deel.models')


# ContractAmendmentPage is one bounded page of amendments.
@dataclass(frozen=True, slots=True)
class ContractAmendmentPage:
    # Amendments contains this page, possibly empty.
    amendments: tuple[ContractAmendment, ...] = ()
    # NextCursor is blank when there are no further pages.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'amendments', _replace_nil_slices(self.amendments, 1))


ContractAmendmentPage.__annotations__['amendments'] = tuple[ContractAmendment, ...] | None
ContractAmendmentPage.__dataclass_fields__['amendments'].type = tuple[ContractAmendment, ...] | None
setattr(ContractAmendmentPage, '__module__', 'dex_connectors.deel.models')


# ListTerminationReasonsInput selects one page of standard reasons.
@dataclass(frozen=True, slots=True)
class ListTerminationReasonsInput:
    # Cursor is the previous page's opaque cursor; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is 1 through 100; zero uses Deel's default of 20.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListTerminationReasonsInput, '__module__', 'dex_connectors.deel.models')


# TerminationReason is a provider-defined reason identifier and label.
@dataclass(frozen=True, slots=True)
class TerminationReason:
    # ID is the reason's provider ID.
    id: str = ''
    # Name is the reason label.
    name: str = ''
    # Frequency is Deel's frequency category.
    frequency: str = ''


setattr(TerminationReason, '__module__', 'dex_connectors.deel.models')


# TerminationReasonPage is one page of standard reasons.
@dataclass(frozen=True, slots=True)
class TerminationReasonPage:
    # Reasons contains this page, possibly empty.
    reasons: tuple[TerminationReason, ...] = ()
    # NextCursor is blank when there are no further pages.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'reasons', _replace_nil_slices(self.reasons, 1))


TerminationReasonPage.__annotations__['reasons'] = tuple[TerminationReason, ...] | None
TerminationReasonPage.__dataclass_fields__['reasons'].type = tuple[TerminationReason, ...] | None
setattr(TerminationReasonPage, '__module__', 'dex_connectors.deel.models')
