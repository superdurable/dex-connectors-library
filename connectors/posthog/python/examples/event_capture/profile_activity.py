# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Send alias, profile, page, and screen events to a test PostHog project."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.posthog import (
    CapturedEvent,
    Connection,
    CreateAliasInput,
    IdentifyPersonInput,
    TrackPageViewInput,
    TrackScreenViewInput,
    new_create_alias_step,
    new_identify_person_step,
    new_track_page_view_step,
    new_track_screen_view_step,
)

CONNECTION_NAME = "posthog"


@dataclass(frozen=True, slots=True)
class ProfileActivityRequest:
    """Synthetic person IDs, a fixed RFC3339 instant, and example activity."""

    distinct_id: str = field(metadata={"dex_json_name": "distinctId"})
    alias: str
    timestamp: str
    plan: str
    page_url: str = field(metadata={"dex_json_name": "pageUrl"})
    screen_name: str = field(metadata={"dex_json_name": "screenName"})


_ACTIVITY = dex.Attribute("posthog-example-profile-activity", ProfileActivityRequest)


# dex:group group-id:posthog-activity group-label:"Profile activity"
# dex:explanation text:"Save the synthetic activity and begin by associating the alias."
class _StartActivity(dex.Step[ProfileActivityRequest]):
    def execute(self, context: dex.Context, input: ProfileActivityRequest) -> dex.StepDecision:
        _ACTIVITY.set(context, input)
        return dex.go_to(dex.StepRef("AliasPostHogExamplePerson"), input)


# dex:group group-id:posthog-activity group-label:"Profile activity"
# dex:explanation text:"Reuse the same synthetic activity after PostHog accepts createAlias."
class _AliasAccepted(dex.Step[MutationResult[CapturedEvent]]):
    def execute(self, context: dex.Context, input: MutationResult[CapturedEvent]) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("IdentifyPostHogExamplePerson"), _ACTIVITY.get(context))


def _create_alias_input(request: ProfileActivityRequest) -> CreateAliasInput:
    return CreateAliasInput(request.distinct_id, request.alias, request.timestamp)


# dex:group group-id:posthog-activity group-label:"Profile activity"
# dex:explanation text:"Reuse the same synthetic activity after PostHog accepts identifyPerson."
class _ProfileIdentified(dex.Step[MutationResult[CapturedEvent]]):
    def execute(self, context: dex.Context, input: MutationResult[CapturedEvent]) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("TrackPostHogExamplePage"), _ACTIVITY.get(context))


def _identify_person_input(request: ProfileActivityRequest) -> IdentifyPersonInput:
    return IdentifyPersonInput(request.distinct_id, request.timestamp, {"plan": request.plan})


# dex:group group-id:posthog-activity group-label:"Profile activity"
# dex:explanation text:"Reuse the same synthetic activity after PostHog accepts trackPageView."
class _PageTracked(dex.Step[MutationResult[CapturedEvent]]):
    def execute(self, context: dex.Context, input: MutationResult[CapturedEvent]) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("TrackPostHogExampleScreen"), _ACTIVITY.get(context))


def _track_page_view_input(request: ProfileActivityRequest) -> TrackPageViewInput:
    return TrackPageViewInput(request.distinct_id, request.page_url, request.timestamp)


# dex:group group-id:posthog-activity group-label:"Profile activity"
# dex:explanation text:"Return the accepted screen event identity."
class _ScreenTracked(dex.Step[MutationResult[CapturedEvent]]):
    def execute(self, context: dex.Context, input: MutationResult[CapturedEvent]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


def _track_screen_view_input(request: ProfileActivityRequest) -> TrackScreenViewInput:
    return TrackScreenViewInput(request.distinct_id, request.screen_name, request.timestamp)


class ProfileActivityFlow(dex.Flow[ProfileActivityRequest]):
    """Capture synthetic activity through the static PostHog connection."""

    def __init__(self, connection: Connection) -> None:
        """Bind the four event Steps to the separately authorized project."""
        self.start = _StartActivity()
        self.create_alias_accepted = _AliasAccepted()
        self.create_alias = new_create_alias_step(
            step_type="AliasPostHogExamplePerson",
            step_input_type=ProfileActivityRequest,
            annotations={
                "groupId": "posthog-activity",
                "groupLabel": "Profile activity",
                "explanation": "Associate the alias with the example person.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_create_alias_input,
            accepted=self.create_alias_accepted,
        )
        self.identify_person_accepted = _ProfileIdentified()
        self.identify_person = new_identify_person_step(
            step_type="IdentifyPostHogExamplePerson",
            step_input_type=ProfileActivityRequest,
            annotations={
                "groupId": "posthog-activity",
                "groupLabel": "Profile activity",
                "explanation": "Set the example person’s plan property.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_identify_person_input,
            accepted=self.identify_person_accepted,
        )
        self.track_page_view_accepted = _PageTracked()
        self.track_page_view = new_track_page_view_step(
            step_type="TrackPostHogExamplePage",
            step_input_type=ProfileActivityRequest,
            annotations={
                "groupId": "posthog-activity",
                "groupLabel": "Profile activity",
                "explanation": "Capture a page view with a public HTTPS URL.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_track_page_view_input,
            accepted=self.track_page_view_accepted,
        )
        self.track_screen_view_accepted = _ScreenTracked()
        self.track_screen_view = new_track_screen_view_step(
            step_type="TrackPostHogExampleScreen",
            step_input_type=ProfileActivityRequest,
            annotations={
                "groupId": "posthog-activity",
                "groupLabel": "Profile activity",
                "explanation": "Capture a named screen view.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_track_screen_view_input,
            accepted=self.track_screen_view_accepted,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "PostHogProfileActivity"

    def get_steps(self) -> dex.StepList[ProfileActivityRequest]:
        """Register the four capture Steps and their accepted outcomes."""
        return dex.StepList.start_step(self.start).other_steps(
            self.create_alias,
            self.create_alias_accepted,
            self.identify_person,
            self.identify_person_accepted,
            self.track_page_view,
            self.track_page_view_accepted,
            self.track_screen_view,
            self.track_screen_view_accepted,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the original activity for subsequent event Steps."""
        return dex.PersistenceSchema.of(_ACTIVITY)
