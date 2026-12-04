// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, StepRef, gracefulComplete, goTo, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { exactIntegerJSONCodec, type Connection, type Operations, type ContentfulReadOutput, type SignedInteger, newGetAssetStep, newListAssetsStep, newGetContentTypeStep, newListContentTypesStep, newGetSpaceStep, newListLocalesStep } from '../../src/index.js';
import { ConnectionName } from './flow.js';

/** Select a published resource by ID or a collection by page. */
export interface DeliverySelection {
  resource: 'space' | 'asset' | 'assets' | 'contentType' | 'contentTypes' | 'locales';
  spaceId: string;
  environmentId?: string;
  resourceId?: string;
  limit?: SignedInteger;
  skip?: SignedInteger;
}

const selectionCodec = exactIntegerJSONCodec<DeliverySelection>();

// dex:group group-id:contentful group-label:"Contentful"
// dex:explanation text:"Route the selection to its Content Delivery API query."
class SelectResource implements Step<DeliverySelection> {
  readonly inputCodec = selectionCodec;
  getStepType(): string { return 'SelectContentfulResource'; }
  execute(_context: Context, input: DeliverySelection): StepDecision {
    if (input.resource === 'asset') return goTo(new StepRef('ContentfulGetAsset'), input);
    if (input.resource === 'assets') return goTo(new StepRef('ContentfulListAssets'), input);
    if (input.resource === 'contentType') return goTo(new StepRef('ContentfulGetContentType'), input);
    if (input.resource === 'contentTypes') return goTo(new StepRef('ContentfulListContentTypes'), input);
    if (input.resource === 'space') return goTo(new StepRef('ContentfulGetSpace'), input);
    if (input.resource === 'locales') return goTo(new StepRef('ContentfulListLocales'), input);
    throw new TypeError('unknown Contentful resource');
  }
}

// dex:group group-id:contentful group-label:"Contentful"
// dex:explanation text:"Return the published Contentful document or collection page."
class ReturnDocument implements Step<QueryResult<ContentfulReadOutput>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ContentfulReadOutput>>();
  getStepType(): string { return 'ReturnContentfulDocument'; }
  execute(_context: Context, input: QueryResult<ContentfulReadOutput>): StepDecision {
    return gracefulComplete(input.value);
  }
}

/** Inspect a published resource or one collection page through the named connection. */
export class InspectDeliveryFlow implements Flow<DeliverySelection> {
  private readonly select = new SelectResource();
  private readonly complete = new ReturnDocument();
  private readonly getAsset;
  private readonly listAssets;
  private readonly getContentType;
  private readonly listContentTypes;
  private readonly getSpace;
  private readonly listLocales;

  /** Bind each resource selection to its own connector Step. */
  constructor(connection: Connection<Operations>) {
    this.getAsset = newGetAssetStep<DeliverySelection>({
      stepType: 'ContentfulGetAsset', inputCodec: selectionCodec, connection, connectionName: ConnectionName,
      annotations: { groupId: 'contentful', groupLabel: 'Contentful', explanation: 'Read a published asset.' },
      mapToOperationInput: input => ({ spaceId: input.spaceId, environmentId: input.environmentId ?? '', assetId: input.resourceId ?? '' }),
      found: new StepRef('ReturnContentfulDocument'),
    });
    this.listAssets = newListAssetsStep<DeliverySelection>({
      stepType: 'ContentfulListAssets', inputCodec: selectionCodec, connection, connectionName: ConnectionName,
      annotations: { groupId: 'contentful', groupLabel: 'Contentful', explanation: 'List one page of published assets.' },
      mapToOperationInput: input => ({ spaceId: input.spaceId, environmentId: input.environmentId ?? '', limit: input.limit, skip: input.skip }),
      listed: new StepRef('ReturnContentfulDocument'),
    });
    this.getContentType = newGetContentTypeStep<DeliverySelection>({
      stepType: 'ContentfulGetContentType', inputCodec: selectionCodec, connection, connectionName: ConnectionName,
      annotations: { groupId: 'contentful', groupLabel: 'Contentful', explanation: 'Read a published content type.' },
      mapToOperationInput: input => ({ spaceId: input.spaceId, environmentId: input.environmentId ?? '', contentTypeId: input.resourceId ?? '' }),
      found: new StepRef('ReturnContentfulDocument'),
    });
    this.listContentTypes = newListContentTypesStep<DeliverySelection>({
      stepType: 'ContentfulListContentTypes', inputCodec: selectionCodec, connection, connectionName: ConnectionName,
      annotations: { groupId: 'contentful', groupLabel: 'Contentful', explanation: 'List one page of content types.' },
      mapToOperationInput: input => ({ spaceId: input.spaceId, environmentId: input.environmentId ?? '', limit: input.limit, skip: input.skip }),
      listed: new StepRef('ReturnContentfulDocument'),
    });
    this.getSpace = newGetSpaceStep<DeliverySelection>({
      stepType: 'ContentfulGetSpace', inputCodec: selectionCodec, connection, connectionName: ConnectionName,
      annotations: { groupId: 'contentful', groupLabel: 'Contentful', explanation: 'Read the space metadata.' },
      mapToOperationInput: input => ({ spaceId: input.spaceId }),
      found: new StepRef('ReturnContentfulDocument'),
    });
    this.listLocales = newListLocalesStep<DeliverySelection>({
      stepType: 'ContentfulListLocales', inputCodec: selectionCodec, connection, connectionName: ConnectionName,
      annotations: { groupId: 'contentful', groupLabel: 'Contentful', explanation: 'List one page of environment locales.' },
      mapToOperationInput: input => ({ spaceId: input.spaceId, environmentId: input.environmentId ?? '', limit: input.limit, skip: input.skip }),
      listed: new StepRef('ReturnContentfulDocument'),
    });
  }

  getFlowType(): string { return 'TypeScriptContentfulInspectDelivery'; }
  getSteps(): StepList<DeliverySelection> {
    return StepList.startStep(this.select).otherSteps(this.getAsset, this.listAssets, this.getContentType, this.listContentTypes, this.getSpace, this.listLocales, this.complete);
  }
}
