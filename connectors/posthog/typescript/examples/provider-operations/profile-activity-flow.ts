// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  newCreateAliasStep, newIdentifyPersonStep, newTrackPageViewStep, newTrackScreenViewStep,
  type CapturedEvent, type Connection,
} from '@superdurable/connector-posthog';

const ConnectionName = 'posthog';

/** Synthetic person IDs, a fixed RFC3339 instant, and example activity. */
export interface ProfileActivityRequest {
  distinctId: string;
  alias: string;
  timestamp: string;
  plan: string;
  pageUrl: string;
  screenName: string;
}

const activity = new Attribute('posthog-example-profile-activity', jsonCodec<ProfileActivityRequest>());

/** Capture synthetic profile activity through the static PostHog connection. */
export class ProfileActivityFlow implements Flow<ProfileActivityRequest> {
  private readonly start = new StartActivity();
  private readonly createAliasAccepted = new AliasAccepted();
  private readonly identifyPersonAccepted = new ProfileIdentified();
  private readonly trackPageViewAccepted = new PageTracked();
  private readonly trackScreenViewAccepted = new ScreenTracked();

  /** Keep the authorized connection outside Flow state. */
  constructor(private readonly connection: Connection) {}

  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PostHogProfileActivity'; }

  /** Register the four capture Steps and their accepted outcomes. */
  getSteps(): StepList<ProfileActivityRequest> {
    const createAlias = newCreateAliasStep<ProfileActivityRequest>({
      stepType: 'AliasPostHogExamplePerson',
      annotations: { groupId: 'posthog-activity', groupLabel: 'Profile activity', explanation: 'Associate the alias with the example person.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: request => ({ distinctId: request.distinctId, timestamp: request.timestamp, alias: request.alias }),
      accepted: this.createAliasAccepted,
    });
    const identifyPerson = newIdentifyPersonStep<ProfileActivityRequest>({
      stepType: 'IdentifyPostHogExamplePerson',
      annotations: { groupId: 'posthog-activity', groupLabel: 'Profile activity', explanation: 'Set the example person’s plan property.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: request => ({ distinctId: request.distinctId, timestamp: request.timestamp, properties: { plan: request.plan } }),
      accepted: this.identifyPersonAccepted,
    });
    const trackPageView = newTrackPageViewStep<ProfileActivityRequest>({
      stepType: 'TrackPostHogExamplePage',
      annotations: { groupId: 'posthog-activity', groupLabel: 'Profile activity', explanation: 'Capture a page view with a public HTTPS URL.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: request => ({ distinctId: request.distinctId, timestamp: request.timestamp, url: request.pageUrl }),
      accepted: this.trackPageViewAccepted,
    });
    const trackScreenView = newTrackScreenViewStep<ProfileActivityRequest>({
      stepType: 'TrackPostHogExampleScreen',
      annotations: { groupId: 'posthog-activity', groupLabel: 'Profile activity', explanation: 'Capture a named screen view.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: request => ({ distinctId: request.distinctId, timestamp: request.timestamp, name: request.screenName }),
      accepted: this.trackScreenViewAccepted,
    });
    return StepList.startStep(this.start).otherSteps(
      createAlias, this.createAliasAccepted,
      identifyPerson, this.identifyPersonAccepted,
      trackPageView, this.trackPageViewAccepted,
      trackScreenView, this.trackScreenViewAccepted,
    );
  }

  /** Persist the original activity for subsequent event Steps. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [activity] }; }
}

// dex:group group-id:posthog-activity group-label:"Profile activity"
// dex:explanation text:"Save the synthetic activity and begin by associating the alias."
class StartActivity implements Step<ProfileActivityRequest> {
  readonly inputCodec = jsonCodec<ProfileActivityRequest>();
  getStepType(): string { return 'StartPostHogProfileActivity'; }
  execute(context: Context, request: ProfileActivityRequest): StepDecision {
    activity.set(context, request);
    return goTo(new StepRef('AliasPostHogExamplePerson'), request);
  }
}

// dex:group group-id:posthog-activity group-label:"Profile activity"
// dex:explanation text:"Reuse the same synthetic activity after PostHog accepts createAlias."
class AliasAccepted implements Step<MutationResult<CapturedEvent>> {
  readonly inputCodec = jsonCodec<MutationResult<CapturedEvent>>();
  getStepType(): string { return 'PostHogAliasAccepted'; }
  execute(context: Context): StepDecision {
    return goTo(new StepRef('IdentifyPostHogExamplePerson'), activity.get(context));
  }
}

// dex:group group-id:posthog-activity group-label:"Profile activity"
// dex:explanation text:"Reuse the same synthetic activity after PostHog accepts identifyPerson."
class ProfileIdentified implements Step<MutationResult<CapturedEvent>> {
  readonly inputCodec = jsonCodec<MutationResult<CapturedEvent>>();
  getStepType(): string { return 'PostHogProfileIdentified'; }
  execute(context: Context): StepDecision {
    return goTo(new StepRef('TrackPostHogExamplePage'), activity.get(context));
  }
}

// dex:group group-id:posthog-activity group-label:"Profile activity"
// dex:explanation text:"Reuse the same synthetic activity after PostHog accepts trackPageView."
class PageTracked implements Step<MutationResult<CapturedEvent>> {
  readonly inputCodec = jsonCodec<MutationResult<CapturedEvent>>();
  getStepType(): string { return 'PostHogPageTracked'; }
  execute(context: Context): StepDecision {
    return goTo(new StepRef('TrackPostHogExampleScreen'), activity.get(context));
  }
}

// dex:group group-id:posthog-activity group-label:"Profile activity"
// dex:explanation text:"Return the accepted screen event identity."
class ScreenTracked implements Step<MutationResult<CapturedEvent>> {
  readonly inputCodec = jsonCodec<MutationResult<CapturedEvent>>();
  getStepType(): string { return 'PostHogScreenTracked'; }
  execute(_context: Context, result: MutationResult<CapturedEvent>): StepDecision {
    return gracefulComplete(result.value);
  }
}
