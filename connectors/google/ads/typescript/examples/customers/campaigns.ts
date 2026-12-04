// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListCampaignsStep,
  type ListCampaignsInput,
  type CampaignPage,
  newGetCampaignStep,
  type GetCampaignInput,
  type CampaignRow,
  newCreateCampaignStep,
  type CreateCampaignInput,
  type CampaignMutationResult,
  newUpdateCampaignStatusStep,
  type UpdateCampaignStatusInput,
  newRemoveCampaignStep,
} from '@superdurable/connector-google-ads';

const ConnectionName = 'google-ads';


/** Read a page of campaigns with performance totals. */
export class ListCampaignsFlow implements Flow<ListCampaignsInput> {
  private readonly completed = new ListCampaignsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GoogleAdsListCampaignsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCampaignsInput> {
    const operation = newListCampaignsStep<ListCampaignsInput>({
      stepType: 'GoogleAdsListCampaigns',
      annotations: { groupId: 'google-ads-campaigns', groupLabel: 'Google Ads Campaigns',
        explanation: 'Read a page of campaigns with performance totals.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-ads-campaigns group-label:"Google Ads Campaigns"
// dex:explanation text:"Return the listed result."
class ListCampaignsCompleted implements Step<QueryResult<CampaignPage>> {
  readonly inputCodec = jsonCodec<QueryResult<CampaignPage>>();
  getStepType(): string { return 'GoogleAdsListCampaignsCompleted'; }
  execute(_context: Context, result: QueryResult<CampaignPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a campaign by customer and campaign ID. */
export class GetCampaignFlow implements Flow<GetCampaignInput> {
  private readonly completed = new GetCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GoogleAdsGetCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetCampaignInput> {
    const operation = newGetCampaignStep<GetCampaignInput>({
      stepType: 'GoogleAdsGetCampaign',
      annotations: { groupId: 'google-ads-campaigns', groupLabel: 'Google Ads Campaigns',
        explanation: 'Read a campaign by customer and campaign ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-ads-campaigns group-label:"Google Ads Campaigns"
// dex:explanation text:"Return the found result."
class GetCampaignCompleted implements Step<QueryResult<CampaignRow>> {
  readonly inputCodec = jsonCodec<QueryResult<CampaignRow>>();
  getStepType(): string { return 'GoogleAdsGetCampaignCompleted'; }
  execute(_context: Context, result: QueryResult<CampaignRow>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a paused Search campaign using an existing budget. */
export class CreateCampaignFlow implements Flow<CreateCampaignInput> {
  private readonly completed = new CreateCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GoogleAdsCreateCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateCampaignInput> {
    const operation = newCreateCampaignStep<CreateCampaignInput>({
      stepType: 'GoogleAdsCreateCampaign',
      annotations: { groupId: 'google-ads-campaigns', groupLabel: 'Google Ads Campaigns',
        explanation: 'Create a paused Search campaign using an existing budget.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-ads-campaigns group-label:"Google Ads Campaigns"
// dex:explanation text:"Return the created result."
class CreateCampaignCompleted implements Step<MutationResult<CampaignMutationResult>> {
  readonly inputCodec = jsonCodec<MutationResult<CampaignMutationResult>>();
  getStepType(): string { return 'GoogleAdsCreateCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a campaign serving status. */
export class UpdateCampaignStatusFlow implements Flow<UpdateCampaignStatusInput> {
  private readonly completed = new UpdateCampaignStatusCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GoogleAdsUpdateCampaignStatusTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateCampaignStatusInput> {
    const operation = newUpdateCampaignStatusStep<UpdateCampaignStatusInput>({
      stepType: 'GoogleAdsUpdateCampaignStatus',
      annotations: { groupId: 'google-ads-campaigns', groupLabel: 'Google Ads Campaigns',
        explanation: 'Replace a campaign serving status.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-ads-campaigns group-label:"Google Ads Campaigns"
// dex:explanation text:"Return the updated result."
class UpdateCampaignStatusCompleted implements Step<MutationResult<CampaignMutationResult>> {
  readonly inputCodec = jsonCodec<MutationResult<CampaignMutationResult>>();
  getStepType(): string { return 'GoogleAdsUpdateCampaignStatusCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove the specified campaign. */
export class RemoveCampaignFlow implements Flow<GetCampaignInput> {
  private readonly completed = new RemoveCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GoogleAdsRemoveCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetCampaignInput> {
    const operation = newRemoveCampaignStep<GetCampaignInput>({
      stepType: 'GoogleAdsRemoveCampaign',
      annotations: { groupId: 'google-ads-campaigns', groupLabel: 'Google Ads Campaigns',
        explanation: 'Remove the specified campaign.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      removed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-ads-campaigns group-label:"Google Ads Campaigns"
// dex:explanation text:"Return the removed result."
class RemoveCampaignCompleted implements Step<MutationResult<CampaignMutationResult>> {
  readonly inputCodec = jsonCodec<MutationResult<CampaignMutationResult>>();
  getStepType(): string { return 'GoogleAdsRemoveCampaignCompleted'; }
  execute(_context: Context, result: MutationResult<CampaignMutationResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}
