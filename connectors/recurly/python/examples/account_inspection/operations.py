# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Recurly account, invoice, plan, and subscription Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.recurly import (
    AccountIdentity,
    AccountLifecycle,
    AccountPage,
    AccountTimeZone,
    CancelSubscriptionInput,
    Connection,
    CreateAccountInput,
    CreatePlanInput,
    DeletedPlan,
    DeletePlanInput,
    GetInvoiceInput,
    GetPlanInput,
    GetSubscriptionInput,
    InvoicePage,
    InvoiceSummary,
    ListAccountsInput,
    ListInvoicesInput,
    ListPlansInput,
    ListSubscriptionsInput,
    PlanPage,
    PlanSummary,
    ReactivateAccountInput,
    ReactivateSubscriptionInput,
    RenamePlanInput,
    SetAccountTimeZoneInput,
    SubscriptionPage,
    SubscriptionSummary,
    new_cancel_subscription_step,
    new_create_account_step,
    new_create_plan_step,
    new_delete_plan_step,
    new_get_invoice_step,
    new_get_plan_step,
    new_get_subscription_step,
    new_list_accounts_step,
    new_list_invoices_step,
    new_list_plans_step,
    new_list_subscriptions_step,
    new_reactivate_account_step,
    new_reactivate_subscription_step,
    new_rename_plan_step,
    new_set_account_time_zone_step,
)

CONNECTION_NAME = "recurly"


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the listed result."
class _ListInvoicesCompleted(dex.Step[QueryResult[InvoicePage]]):
    def get_step_type(self) -> str:
        return "RecurlyListInvoicesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[InvoicePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListInvoicesFlow(dex.Flow[ListInvoicesInput]):
    """List one bounded page of invoice states."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListInvoicesCompleted()
        self._operation = new_list_invoices_step(
            step_type="RecurlyListInvoices",
            step_input_type=ListInvoicesInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "List one bounded page of invoice states.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlyListInvoicesPython"

    def get_steps(self) -> dex.StepList[ListInvoicesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the found result."
class _GetInvoiceCompleted(dex.Step[QueryResult[InvoiceSummary]]):
    def get_step_type(self) -> str:
        return "RecurlyGetInvoiceCompleted"

    def execute(self, context: dex.Context, input: QueryResult[InvoiceSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetInvoiceFlow(dex.Flow[GetInvoiceInput]):
    """Read one invoice state by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetInvoiceCompleted()
        self._operation = new_get_invoice_step(
            step_type="RecurlyGetInvoice",
            step_input_type=GetInvoiceInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "Read one invoice state by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlyGetInvoicePython"

    def get_steps(self) -> dex.StepList[GetInvoiceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the listed result."
class _ListPlansCompleted(dex.Step[QueryResult[PlanPage]]):
    def get_step_type(self) -> str:
        return "RecurlyListPlansCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PlanPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPlansFlow(dex.Flow[ListPlansInput]):
    """List one bounded page of plan identities."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPlansCompleted()
        self._operation = new_list_plans_step(
            step_type="RecurlyListPlans",
            step_input_type=ListPlansInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "List one bounded page of plan identities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlyListPlansPython"

    def get_steps(self) -> dex.StepList[ListPlansInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the found result."
class _GetPlanCompleted(dex.Step[QueryResult[PlanSummary]]):
    def get_step_type(self) -> str:
        return "RecurlyGetPlanCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PlanSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetPlanFlow(dex.Flow[GetPlanInput]):
    """Read one plan identity by ID or code."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetPlanCompleted()
        self._operation = new_get_plan_step(
            step_type="RecurlyGetPlan",
            step_input_type=GetPlanInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "Read one plan identity by ID or code.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlyGetPlanPython"

    def get_steps(self) -> dex.StepList[GetPlanInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the created result."
class _CreatePlanCompleted(dex.Step[MutationResult[PlanSummary]]):
    def get_step_type(self) -> str:
        return "RecurlyCreatePlanCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PlanSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreatePlanFlow(dex.Flow[CreatePlanInput]):
    """Create a fixed-price plan with a call-derived unique code."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreatePlanCompleted()
        self._operation = new_create_plan_step(
            step_type="RecurlyCreatePlan",
            step_input_type=CreatePlanInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "Create a fixed-price plan with a call-derived unique code.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlyCreatePlanPython"

    def get_steps(self) -> dex.StepList[CreatePlanInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the renamed result."
class _RenamePlanCompleted(dex.Step[MutationResult[PlanSummary]]):
    def get_step_type(self) -> str:
        return "RecurlyRenamePlanCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PlanSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RenamePlanFlow(dex.Flow[RenamePlanInput]):
    """Replace a plan's displayed name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RenamePlanCompleted()
        self._operation = new_rename_plan_step(
            step_type="RecurlyRenamePlan",
            step_input_type=RenamePlanInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "Replace a plan's displayed name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            renamed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlyRenamePlanPython"

    def get_steps(self) -> dex.StepList[RenamePlanInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the deleted result."
class _DeletePlanCompleted(dex.Step[MutationResult[DeletedPlan]]):
    def get_step_type(self) -> str:
        return "RecurlyDeletePlanCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedPlan]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeletePlanFlow(dex.Flow[DeletePlanInput]):
    """Remove a plan from future use."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeletePlanCompleted()
        self._operation = new_delete_plan_step(
            step_type="RecurlyDeletePlan",
            step_input_type=DeletePlanInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "Remove a plan from future use.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlyDeletePlanPython"

    def get_steps(self) -> dex.StepList[DeletePlanInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the listed result."
class _ListSubscriptionsCompleted(dex.Step[QueryResult[SubscriptionPage]]):
    def get_step_type(self) -> str:
        return "RecurlyListSubscriptionsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscriptionPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSubscriptionsFlow(dex.Flow[ListSubscriptionsInput]):
    """List one bounded page of subscription states."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListSubscriptionsCompleted()
        self._operation = new_list_subscriptions_step(
            step_type="RecurlyListSubscriptions",
            step_input_type=ListSubscriptionsInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "List one bounded page of subscription states.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlyListSubscriptionsPython"

    def get_steps(self) -> dex.StepList[ListSubscriptionsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the found result."
class _GetSubscriptionCompleted(dex.Step[QueryResult[SubscriptionSummary]]):
    def get_step_type(self) -> str:
        return "RecurlyGetSubscriptionCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SubscriptionSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSubscriptionFlow(dex.Flow[GetSubscriptionInput]):
    """Read one subscription state by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSubscriptionCompleted()
        self._operation = new_get_subscription_step(
            step_type="RecurlyGetSubscription",
            step_input_type=GetSubscriptionInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "Read one subscription state by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlyGetSubscriptionPython"

    def get_steps(self) -> dex.StepList[GetSubscriptionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the cancelled result."
class _CancelSubscriptionCompleted(dex.Step[MutationResult[SubscriptionSummary]]):
    def get_step_type(self) -> str:
        return "RecurlyCancelSubscriptionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriptionSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelSubscriptionFlow(dex.Flow[CancelSubscriptionInput]):
    """Cancel a subscription at its term end."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelSubscriptionCompleted()
        self._operation = new_cancel_subscription_step(
            step_type="RecurlyCancelSubscription",
            step_input_type=CancelSubscriptionInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "Cancel a subscription at its term end.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            cancelled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlyCancelSubscriptionPython"

    def get_steps(self) -> dex.StepList[CancelSubscriptionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the reactivated result."
class _ReactivateSubscriptionCompleted(dex.Step[MutationResult[SubscriptionSummary]]):
    def get_step_type(self) -> str:
        return "RecurlyReactivateSubscriptionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SubscriptionSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ReactivateSubscriptionFlow(dex.Flow[ReactivateSubscriptionInput]):
    """Reactivate a cancelled subscription before expiration."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ReactivateSubscriptionCompleted()
        self._operation = new_reactivate_subscription_step(
            step_type="RecurlyReactivateSubscription",
            step_input_type=ReactivateSubscriptionInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "Reactivate a cancelled subscription before expiration.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            reactivated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlyReactivateSubscriptionPython"

    def get_steps(self) -> dex.StepList[ReactivateSubscriptionInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the listed result."
class _ListAccountsCompleted(dex.Step[QueryResult[AccountPage]]):
    def get_step_type(self) -> str:
        return "RecurlyListAccountsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[AccountPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAccountsFlow(dex.Flow[ListAccountsInput]):
    """List one bounded page of account identities."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListAccountsCompleted()
        self._operation = new_list_accounts_step(
            step_type="RecurlyListAccounts",
            step_input_type=ListAccountsInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "List one bounded page of account identities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlyListAccountsPython"

    def get_steps(self) -> dex.StepList[ListAccountsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the updated result."
class _SetAccountTimeZoneCompleted(dex.Step[MutationResult[AccountTimeZone]]):
    def get_step_type(self) -> str:
        return "RecurlySetAccountTimeZoneCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AccountTimeZone]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SetAccountTimeZoneFlow(dex.Flow[SetAccountTimeZoneInput]):
    """Replace an account's preferred IANA time zone."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SetAccountTimeZoneCompleted()
        self._operation = new_set_account_time_zone_step(
            step_type="RecurlySetAccountTimeZone",
            step_input_type=SetAccountTimeZoneInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "Replace an account's preferred IANA time zone.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlySetAccountTimeZonePython"

    def get_steps(self) -> dex.StepList[SetAccountTimeZoneInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the reactivated result."
class _ReactivateAccountCompleted(dex.Step[MutationResult[AccountLifecycle]]):
    def get_step_type(self) -> str:
        return "RecurlyReactivateAccountCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AccountLifecycle]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ReactivateAccountFlow(dex.Flow[ReactivateAccountInput]):
    """Reactivate an inactive account without restoring deleted billing details."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ReactivateAccountCompleted()
        self._operation = new_reactivate_account_step(
            step_type="RecurlyReactivateAccount",
            step_input_type=ReactivateAccountInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "Reactivate an inactive account without restoring deleted billing details.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            reactivated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlyReactivateAccountPython"

    def get_steps(self) -> dex.StepList[ReactivateAccountInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:recurly group-label:"Recurly"
# dex:explanation text:"Return the created result."
class _CreateAccountCompleted(dex.Step[MutationResult[AccountIdentity]]):
    def get_step_type(self) -> str:
        return "RecurlyCreateAccountCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AccountIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateAccountFlow(dex.Flow[CreateAccountInput]):
    """Create an account with a call-derived unique code."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateAccountCompleted()
        self._operation = new_create_account_step(
            step_type="RecurlyCreateAccount",
            step_input_type=CreateAccountInput,
            annotations={
                "groupId": "recurly",
                "groupLabel": "Recurly",
                "explanation": "Create an account with a call-derived unique code.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RecurlyCreateAccountPython"

    def get_steps(self) -> dex.StepList[CreateAccountInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
