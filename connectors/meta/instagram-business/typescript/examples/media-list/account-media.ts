// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute,
  StepList,
  StepRef,
  goTo,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetAccountStep,
  newGetMediaStep,
  newListMediaStep,
  type Connection,
  type GetMediaInput,
  type InstagramAccount,
  type InstagramMedia,
  type ListMediaInput,
  type MediaListPage,
} from '@superdurable/connector-meta-instagram-business';

const ConnectionName = 'instagram-business';
const accountAttribute = new Attribute<InstagramAccount>(
  'instagram-first-media-account',
  jsonCodec<InstagramAccount>(),
);

/** Select the professional Instagram account linked to a Facebook Page. */
export interface AccountRequest {
  /** Numeric Instagram account ID. */
  igUserId: string;
}

/** Read a professional account and inspect the first media object on its first page. */
export class AccountMediaFlow implements Flow<AccountRequest> {
  private readonly account;
  private readonly page;
  private readonly detail;
  private readonly listAccountMedia = new ListAccountMedia();
  private readonly select = new SelectInstagramMedia();
  private readonly complete = new ReturnAccountMedia();

  /** Bind all three independent reads to the same named connection. */
  constructor(connection: Connection) {
    this.account = newGetAccountStep<AccountRequest>({
      stepType: 'GetInstagramAccount',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ListInstagramAccountMedia'),
      annotations: {
        groupId: 'instagram',
        groupLabel: 'Instagram Business',
        explanation: 'Read the public professional profile.',
      },
    });
    this.page = newListMediaStep<ListMediaInput>({
      stepType: 'ReadInstagramMediaPage',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectInstagramMedia'),
      annotations: {
        groupId: 'instagram',
        groupLabel: 'Instagram Business',
        explanation: 'List the first page of media for the returned account.',
      },
    });
    this.detail = newGetMediaStep<GetMediaInput>({
      stepType: 'GetInstagramMedia',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnInstagramAccountMedia'),
      annotations: {
        groupId: 'instagram',
        groupLabel: 'Instagram Business',
        explanation: 'Read public metadata for the first media ID.',
      },
    });
  }
  /** Return the registered Flow name. */
  getFlowType(): string {
    return 'InstagramBusinessAccountMediaTypeScript';
  }
  /** Register each provider read and its result handler. */
  getSteps(): StepList<AccountRequest> {
    return StepList.startStep(this.account).otherSteps(
      this.listAccountMedia,
      this.page,
      this.select,
      this.detail,
      this.complete,
    );
  }
  /** Persist the account so later Steps can return it with the selected media. */
  getPersistenceSchema(): PersistenceSchema {
    return { attributes: [accountAttribute] };
  }
}

// dex:group group-id:instagram group-label:"Instagram Business"
// dex:explanation text:"Save the returned account and request its first media page."
class ListAccountMedia implements Step<QueryResult<InstagramAccount>> {
  getStepType(): string {
    return 'ListInstagramAccountMedia';
  }
  execute(context: Context, result: QueryResult<InstagramAccount>): StepDecision {
    accountAttribute.set(context, result.value);
    return goTo(new StepRef('ReadInstagramMediaPage'), { igUserId: result.value.id });
  }
}

// dex:group group-id:instagram group-label:"Instagram Business"
// dex:explanation text:"Read the first listed media object, or return the account alone for an empty page."
class SelectInstagramMedia implements Step<QueryResult<MediaListPage>> {
  getStepType(): string {
    return 'SelectInstagramMedia';
  }
  execute(context: Context, result: QueryResult<MediaListPage>): StepDecision {
    const first = result.value.media?.[0];
    if (!first) return gracefulComplete({ account: accountAttribute.get(context), media: null });
    return goTo(new StepRef('GetInstagramMedia'), { mediaId: first.id });
  }
}

// dex:group group-id:instagram group-label:"Instagram Business"
// dex:explanation text:"Return the account with the selected media detail."
class ReturnAccountMedia implements Step<QueryResult<InstagramMedia>> {
  getStepType(): string {
    return 'ReturnInstagramAccountMedia';
  }
  execute(context: Context, result: QueryResult<InstagramMedia>): StepDecision {
    return gracefulComplete({ account: accountAttribute.get(context), media: result.value });
  }
}
