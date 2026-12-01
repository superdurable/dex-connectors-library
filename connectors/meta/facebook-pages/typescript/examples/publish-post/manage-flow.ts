// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import { newDeletePostStep, newUpdatePostStep, type ChangedPost, type Connection, type UpdatePostInput } from '@superdurable/connector-meta-facebook-pages';

const ConnectionName = 'facebook-pages';

/** Replace and then delete a post selected by the caller. */
export class UpdateAndDeletePostFlow implements Flow<UpdatePostInput> {
  private readonly complete = new CompleteDeletion();
  /** Bind both operations to the static Page connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable post management Flow identity. */
  getFlowType(): string { return 'FacebookPagesUpdateAndDeleteTypeScript'; }
  /** Register the update and delete operations in order. */
  getSteps(): StepList<UpdatePostInput> {
    const deletePost = newDeletePostStep<MutationResult<ChangedPost>>({
      stepType: 'DeleteFacebookExamplePost',
      annotations: { groupId: 'page-post', groupLabel: 'Facebook Page Post', explanation: 'Delete the disposable post updated by the Flow.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: result => ({ postId: result.value.postId }),
      deleted: this.complete,
    });
    return StepList.startStep(newUpdatePostStep<UpdatePostInput>({
      stepType: 'UpdateFacebookExamplePost',
      annotations: { groupId: 'page-post', groupLabel: 'Facebook Page Post', explanation: 'Replace the disposable post message.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: deletePost,
    })).otherSteps(deletePost, this.complete);
  }
}

// dex:group group-id:page-post group-label:"Facebook Page Post"
// dex:explanation text:"Return the identity of the deleted post."
class CompleteDeletion implements Step<MutationResult<ChangedPost>> {
  readonly inputCodec = jsonCodec<MutationResult<ChangedPost>>();
  getStepType(): string { return 'CompleteFacebookExampleDeletion'; }
  execute(_context: Context, result: MutationResult<ChangedPost>): StepDecision {
    return gracefulComplete(result.value);
  }
}
