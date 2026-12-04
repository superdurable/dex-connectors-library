// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newCreateStoryStep, newDeleteStoryStep, newSearchStoriesStep, newUpdateStoryStep,
  type Connection, type DeleteStoryInput, type DeleteStoryOutput, type SearchStoriesInput,
  type SearchStoriesOutput, type StoryMetadata, type UpdateStoryInput,
} from '@superdurable/connector-shortcut';

const ConnectionName = 'shortcut';

/** A test workflow state, initial title, and replacement title. */
export interface StoryLifecycleRequest { workflowStateId: string; title: string; updatedTitle: string }

const storyRequest = new Attribute('shortcut-test-story-request', jsonCodec<StoryLifecycleRequest>());

/** Search a page of compact story summaries. */
export class StorySearchFlow implements Flow<SearchStoriesInput> {
  private readonly complete = new Listed();
  /** Keep the connection outside Flow state. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable search Flow identity. */
  getFlowType(): string { return 'ShortcutStorySearchTypeScript'; }
  /** Register the search and its completion Step. */
  getSteps(): StepList<SearchStoriesInput> {
    const list = newSearchStoriesStep<SearchStoriesInput>({
      stepType: 'SearchShortcutStories',
      annotations: { groupId: 'shortcut-story', groupLabel: 'Shortcut Story', explanation: 'Search one page of compact story summaries.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(list).otherSteps(this.complete);
  }
}

/** Create, rename, and remove a disposable Story. */
export class StoryLifecycleFlow implements Flow<StoryLifecycleRequest> {
  private readonly start = new StartLifecycle();
  private readonly created = new Created();
  private readonly updated = new Updated();
  private readonly deleted = new Deleted();
  /** Keep the connection outside Flow state. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable lifecycle Flow identity. */
  getFlowType(): string { return 'ShortcutTestStoryLifecycleTypeScript'; }
  /** Register the create, update, and delete Steps. */
  getSteps(): StepList<StoryLifecycleRequest> {
    const create = newCreateStoryStep<StoryLifecycleRequest>({
      stepType: 'CreateShortcutTestStory',
      annotations: { groupId: 'shortcut-story', groupLabel: 'Shortcut Story', explanation: 'Create a disposable story in the supplied test workflow state.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => ({ workflowStateId: input.workflowStateId, name: input.title, storyType: 'chore' }),
      created: this.created,
    });
    const update = newUpdateStoryStep<UpdateStoryInput>({
      stepType: 'UpdateShortcutTestStory',
      annotations: { groupId: 'shortcut-story', groupLabel: 'Shortcut Story', explanation: 'Set the title on the newly created Story.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.updated,
    });
    const remove = newDeleteStoryStep<DeleteStoryInput>({
      stepType: 'DeleteShortcutTestStory',
      annotations: { groupId: 'shortcut-story', groupLabel: 'Shortcut Story', explanation: 'Delete the disposable Story by ID.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.deleted,
    });
    return StepList.startStep(this.start).otherSteps(create, this.created, update, this.updated, remove, this.deleted);
  }
  /** Register the request used to rename the Story after creation. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [storyRequest] }; }
}

// dex:group group-id:shortcut-story group-label:"Shortcut Story"
// dex:explanation text:"Return the story summaries from this page."
class Listed implements Step<QueryResult<SearchStoriesOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<SearchStoriesOutput>>();
  getStepType(): string { return 'ShortcutSearchCompleted'; }
  execute(_context: Context, result: QueryResult<SearchStoriesOutput>): StepDecision { return gracefulComplete(result.value); }
}

// dex:group group-id:shortcut-story group-label:"Shortcut Story"
// dex:explanation text:"Persist the title and begin creating a disposable test story."
class StartLifecycle implements Step<StoryLifecycleRequest> {
  readonly inputCodec = jsonCodec<StoryLifecycleRequest>();
  getStepType(): string { return 'StartShortcutTestStoryLifecycle'; }
  execute(context: Context, request: StoryLifecycleRequest): StepDecision {
    storyRequest.set(context, request);
    return goTo(new StepRef('CreateShortcutTestStory'), request);
  }
}

// dex:group group-id:shortcut-story group-label:"Shortcut Story"
// dex:explanation text:"Rename the newly created Story by its provider ID."
class Created implements Step<MutationResult<StoryMetadata>> {
  readonly inputCodec = jsonCodec<MutationResult<StoryMetadata>>();
  getStepType(): string { return 'ShortcutTestStoryCreated'; }
  execute(context: Context, result: MutationResult<StoryMetadata>): StepDecision {
    return goTo(new StepRef('UpdateShortcutTestStory'), { storyId: result.value.storyId, name: storyRequest.get(context).updatedTitle });
  }
}

// dex:group group-id:shortcut-story group-label:"Shortcut Story"
// dex:explanation text:"Remove the same test Story after its title is changed."
class Updated implements Step<MutationResult<StoryMetadata>> {
  readonly inputCodec = jsonCodec<MutationResult<StoryMetadata>>();
  getStepType(): string { return 'ShortcutTestStoryUpdated'; }
  execute(_context: Context, result: MutationResult<StoryMetadata>): StepDecision {
    return goTo(new StepRef('DeleteShortcutTestStory'), { storyId: result.value.storyId });
  }
}

// dex:group group-id:shortcut-story group-label:"Shortcut Story"
// dex:explanation text:"Return the ID of the test Story that was removed."
class Deleted implements Step<MutationResult<DeleteStoryOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<DeleteStoryOutput>>();
  getStepType(): string { return 'ShortcutTestStoryDeleted'; }
  execute(_context: Context, result: MutationResult<DeleteStoryOutput>): StepDecision { return gracefulComplete(result.value); }
}
