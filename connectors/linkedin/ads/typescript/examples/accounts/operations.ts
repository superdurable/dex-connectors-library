// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListCampaignGroupsStep,
  type ListCampaignGroupsInput,
  type CampaignGroupsPage,
  newListCampaignsStep,
  type ListCampaignsInput,
  type CampaignsPage,
  newListCreativesStep,
  type ListCreativesInput,
  type CreativesPage,
  newGetAdAccountStep,
  type GetAdAccountInput,
  type AdAccount,
  newGetCampaignGroupStep,
  type GetCampaignGroupInput,
  type CampaignGroup,
  newGetCampaignStep,
  type GetCampaignInput,
  type Campaign,
  newGetCreativeStep,
  type GetCreativeInput,
  type Creative,
} from '@superdurable/connector-linkedin-ads';

const ConnectionName = 'linkedin-ads';


/** Read campaign groups by status. */
export class ListCampaignGroupsFlow implements Flow<ListCampaignGroupsInput> {
  private readonly completed = new ListCampaignGroupsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'LinkedInAdsListCampaignGroupsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCampaignGroupsInput> {
    const operation = newListCampaignGroupsStep<ListCampaignGroupsInput>({
      stepType: 'LinkedInAdsListCampaignGroups',
      annotations: { groupId: 'linkedin-ads', groupLabel: 'LinkedIn Ads',
        explanation: 'Read campaign groups by status.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:linkedin-ads group-label:"LinkedIn Ads"
// dex:explanation text:"Return the listed result."
class ListCampaignGroupsCompleted implements Step<QueryResult<CampaignGroupsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<CampaignGroupsPage>>();
  getStepType(): string { return 'LinkedInAdsListCampaignGroupsCompleted'; }
  execute(_context: Context, result: QueryResult<CampaignGroupsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read campaigns by status. */
export class ListCampaignsFlow implements Flow<ListCampaignsInput> {
  private readonly completed = new ListCampaignsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'LinkedInAdsListCampaignsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCampaignsInput> {
    const operation = newListCampaignsStep<ListCampaignsInput>({
      stepType: 'LinkedInAdsListCampaigns',
      annotations: { groupId: 'linkedin-ads', groupLabel: 'LinkedIn Ads',
        explanation: 'Read campaigns by status.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:linkedin-ads group-label:"LinkedIn Ads"
// dex:explanation text:"Return the listed result."
class ListCampaignsCompleted implements Step<QueryResult<CampaignsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<CampaignsPage>>();
  getStepType(): string { return 'LinkedInAdsListCampaignsCompleted'; }
  execute(_context: Context, result: QueryResult<CampaignsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read creatives for one campaign. */
export class ListCreativesFlow implements Flow<ListCreativesInput> {
  private readonly completed = new ListCreativesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'LinkedInAdsListCreativesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCreativesInput> {
    const operation = newListCreativesStep<ListCreativesInput>({
      stepType: 'LinkedInAdsListCreatives',
      annotations: { groupId: 'linkedin-ads', groupLabel: 'LinkedIn Ads',
        explanation: 'Read creatives for one campaign.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:linkedin-ads group-label:"LinkedIn Ads"
// dex:explanation text:"Return the listed result."
class ListCreativesCompleted implements Step<QueryResult<CreativesPage>> {
  readonly inputCodec = jsonCodec<QueryResult<CreativesPage>>();
  getStepType(): string { return 'LinkedInAdsListCreativesCompleted'; }
  execute(_context: Context, result: QueryResult<CreativesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one advertising account. */
export class GetAdAccountFlow implements Flow<GetAdAccountInput> {
  private readonly completed = new GetAdAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'LinkedInAdsGetAdAccountTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetAdAccountInput> {
    const operation = newGetAdAccountStep<GetAdAccountInput>({
      stepType: 'LinkedInAdsGetAdAccount',
      annotations: { groupId: 'linkedin-ads', groupLabel: 'LinkedIn Ads',
        explanation: 'Read one advertising account.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:linkedin-ads group-label:"LinkedIn Ads"
// dex:explanation text:"Return the found result."
class GetAdAccountCompleted implements Step<QueryResult<AdAccount>> {
  readonly inputCodec = jsonCodec<QueryResult<AdAccount>>();
  getStepType(): string { return 'LinkedInAdsGetAdAccountCompleted'; }
  execute(_context: Context, result: QueryResult<AdAccount>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one campaign group. */
export class GetCampaignGroupFlow implements Flow<GetCampaignGroupInput> {
  private readonly completed = new GetCampaignGroupCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'LinkedInAdsGetCampaignGroupTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetCampaignGroupInput> {
    const operation = newGetCampaignGroupStep<GetCampaignGroupInput>({
      stepType: 'LinkedInAdsGetCampaignGroup',
      annotations: { groupId: 'linkedin-ads', groupLabel: 'LinkedIn Ads',
        explanation: 'Read one campaign group.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:linkedin-ads group-label:"LinkedIn Ads"
// dex:explanation text:"Return the found result."
class GetCampaignGroupCompleted implements Step<QueryResult<CampaignGroup>> {
  readonly inputCodec = jsonCodec<QueryResult<CampaignGroup>>();
  getStepType(): string { return 'LinkedInAdsGetCampaignGroupCompleted'; }
  execute(_context: Context, result: QueryResult<CampaignGroup>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one campaign. */
export class GetCampaignFlow implements Flow<GetCampaignInput> {
  private readonly completed = new GetCampaignCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'LinkedInAdsGetCampaignTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetCampaignInput> {
    const operation = newGetCampaignStep<GetCampaignInput>({
      stepType: 'LinkedInAdsGetCampaign',
      annotations: { groupId: 'linkedin-ads', groupLabel: 'LinkedIn Ads',
        explanation: 'Read one campaign.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:linkedin-ads group-label:"LinkedIn Ads"
// dex:explanation text:"Return the found result."
class GetCampaignCompleted implements Step<QueryResult<Campaign>> {
  readonly inputCodec = jsonCodec<QueryResult<Campaign>>();
  getStepType(): string { return 'LinkedInAdsGetCampaignCompleted'; }
  execute(_context: Context, result: QueryResult<Campaign>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one creative by its sponsored creative URN. */
export class GetCreativeFlow implements Flow<GetCreativeInput> {
  private readonly completed = new GetCreativeCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'LinkedInAdsGetCreativeTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetCreativeInput> {
    const operation = newGetCreativeStep<GetCreativeInput>({
      stepType: 'LinkedInAdsGetCreative',
      annotations: { groupId: 'linkedin-ads', groupLabel: 'LinkedIn Ads',
        explanation: 'Read one creative by its sponsored creative URN.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:linkedin-ads group-label:"LinkedIn Ads"
// dex:explanation text:"Return the found result."
class GetCreativeCompleted implements Step<QueryResult<Creative>> {
  readonly inputCodec = jsonCodec<QueryResult<Creative>>();
  getStepType(): string { return 'LinkedInAdsGetCreativeCompleted'; }
  execute(_context: Context, result: QueryResult<Creative>): StepDecision {
    return gracefulComplete(result.value);
  }
}
