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


# GetFunctionInput identifies one Lambda function in the configured Region.
@dataclass(frozen=True, slots=True)
class GetFunctionInput:
    function_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'functionName'})


setattr(GetFunctionInput, '__module__', 'dex_connectors.amazon_lambda.models')


# FunctionDetails returns the stable identity of a Lambda function.
@dataclass(frozen=True, slots=True)
class FunctionDetails:
    name: str = ''
    arn: str = ''


setattr(FunctionDetails, '__module__', 'dex_connectors.amazon_lambda.models')


# ListFunctionsInput selects a bounded page of functions in the configured Region.
@dataclass(frozen=True, slots=True)
class ListFunctionsInput:
    # Marker resumes from a prior page's NextMarker; blank starts at the beginning.
    marker: str = ''
    # MaxItems requests 1 to 50 functions; zero uses AWS's page size.
    max_items: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxItems'})


setattr(ListFunctionsInput, '__module__', 'dex_connectors.amazon_lambda.models')


# FunctionPage contains one page of function identities and its continuation marker.
@dataclass(frozen=True, slots=True)
class FunctionPage:
    # Functions are the identities returned in this page.
    functions: tuple[FunctionDetails, ...] = ()
    # NextMarker resumes the next page; blank means the list is complete.
    next_marker: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextMarker'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'functions', _replace_nil_slices(self.functions, 1))


FunctionPage.__annotations__['functions'] = tuple[FunctionDetails, ...] | None
FunctionPage.__dataclass_fields__['functions'].type = tuple[FunctionDetails, ...] | None
setattr(FunctionPage, '__module__', 'dex_connectors.amazon_lambda.models')


# UpdateFunctionDescriptionInput sets the complete description of one function.
@dataclass(frozen=True, slots=True)
class UpdateFunctionDescriptionInput:
    # FunctionName identifies the unpublished function configuration.
    function_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'functionName'})
    # Description replaces the entire description; blank clears it.
    description: str = ''


setattr(UpdateFunctionDescriptionInput, '__module__', 'dex_connectors.amazon_lambda.models')


# DeleteFunctionInput identifies a complete function to delete.
@dataclass(frozen=True, slots=True)
class DeleteFunctionInput:
    # FunctionName identifies the complete function and all its versions and aliases.
    function_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'functionName'})


setattr(DeleteFunctionInput, '__module__', 'dex_connectors.amazon_lambda.models')


# FunctionWriteResult confirms the function is absent after a deletion.
@dataclass(frozen=True, slots=True)
class FunctionWriteResult:
    # Applied confirms the function is absent.
    applied: bool = False


setattr(FunctionWriteResult, '__module__', 'dex_connectors.amazon_lambda.models')
