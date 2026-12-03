// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, forceFail, goTo, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import { newAddProjectItemStep, newListProjectItemsStep, newSetProjectItemFieldStep, type AddedProjectItem, type Connection, type ProjectItem, type ProjectItemPage, type SetProjectItemFieldInput, type UpdatedProjectItemField } from '@superdurable/connector-github';

/** Static GitHub connection selected in Dex Web; it must use the github-oauth-projects method. */
export const ConnectionName = 'github-project-items';
/** Project items read per page. */
export const ProjectItemPageSize = 50;
/** Pages read to find the added item's values. */
export const MaxProjectItemPages = 3;
/** Field updates one run makes. */
export const MaxFieldUpdates = 10;

/** One requested field value, named by field name; it sets exactly one value or clears the field. */
export interface FieldUpdate { fieldName: string; text?: string; number?: number; date?: string; singleSelectOptionName?: string; clear?: boolean }
/** The project, the issue or pull request to add, and the field values to set on its item. */
export interface ProjectItemsInput { owner: string; projectNumber: number; contentUrl: string; fieldUpdates?: FieldUpdate[] }
/** Durable input of one project item page read. */
export interface ProjectItemPageRequest { owner: string; projectNumber: number; cursor?: string }
/** Durable record of one run that the Flow returns. */
export interface ProjectItemsReport {
  input: ProjectItemsInput;
  status: 'addingItem' | 'settingFields' | 'readingItems' | 'completed' | 'itemNotListed';
  addedItem?: AddedProjectItem;
  updatedFields: UpdatedProjectItemField[];
  itemPagesRead: number;
  /** The added item as the project lists it, with every field value, including values edited by hand. */
  item?: ProjectItem;
}

const report = new Attribute<ProjectItemsReport>('github-project-items-report', jsonCodec<ProjectItemsReport>());

/** Add an issue or pull request to a GitHub Project, set fields by name, and read the item back. */
export class ProjectItemsFlow implements Flow<ProjectItemsInput> {
  private readonly start = new StartProjectItem();
  private readonly recordAdded = new RecordAddedItem();
  private readonly recordField = new RecordFieldUpdate();
  private readonly recordItems = new RecordProjectItems();
  /** Bind the static provider connection. */ constructor(private readonly connection: Connection) { if (!connection) throw new TypeError('GitHub connection is required'); }
  /** Stable Flow identity. */ getFlowType(): string { return 'GitHubProjectItemsFlow'; }
  /** Register the addition, field update, and read-back Steps. */
  getSteps(): StepList<ProjectItemsInput> {
    return StepList.startStep(this.start).otherSteps(
      newAddProjectItemStep({
        stepType: 'AddGitHubProjectItem',
        annotations: { groupId: 'item-addition', groupLabel: 'Item addition', explanation: 'Add the issue or pull request to the project; a repeat returns the existing item.' },
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: (input: ProjectItemsInput) => ({ owner: input.owner, projectNumber: input.projectNumber, contentUrl: input.contentUrl }),
        added: this.recordAdded,
      }),
      this.recordAdded,
      newSetProjectItemFieldStep({
        stepType: 'SetGitHubProjectItemField',
        annotations: { groupId: 'field-updates', groupLabel: 'Field updates', explanation: 'Set one field of the added item by field name; a repeat sends the same value again.' },
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: (input: SetProjectItemFieldInput) => input,
        updated: this.recordField,
      }),
      this.recordField,
      newListProjectItemsStep({
        stepType: 'ListGitHubProjectItems',
        annotations: { groupId: 'item-read-back', groupLabel: 'Item read-back', explanation: "List one page of project items to read the added item's field values." },
        connection: this.connection, connectionName: ConnectionName,
        mapToOperationInput: (request: ProjectItemPageRequest) => ({ owner: request.owner, projectNumber: request.projectNumber, pageSize: ProjectItemPageSize, ...(request.cursor ? { cursor: request.cursor } : {}) }),
        listed: this.recordItems,
      }),
      this.recordItems,
    );
  }
  /** Register the run report. */ getPersistenceSchema(): PersistenceSchema { return { attributes: [report] }; }
}

// dex:group group-id:request group-label:"Request"
// dex:explanation text:"Record the requested item and field values before adding the item."
/** Record the request and add the item. */
export class StartProjectItem implements Step<ProjectItemsInput> {
  /** Stable Step identity. */ getStepType(): string { return 'StartGitHubProjectItem'; }
  /** Persist the request before any provider call. */
  execute(context: Context, input: ProjectItemsInput): StepDecision {
    if ((input.fieldUpdates?.length ?? 0) > MaxFieldUpdates) return forceFail('fieldUpdates holds more than 10 updates');
    report.set(context, { input, status: 'addingItem', updatedFields: [], itemPagesRead: 0 });
    return goTo(new StepRef('AddGitHubProjectItem'), input);
  }
}

// dex:group group-id:item-addition group-label:"Item addition"
// dex:explanation text:"Record the added item, then set the first requested field or read the item back."
/** Record the added item, then set the first field or read the item back. */
export class RecordAddedItem implements Step<MutationResult<AddedProjectItem>> {
  /** Stable Step identity. */ getStepType(): string { return 'RecordAddedGitHubProjectItem'; }
  /** Persist the item's identity. */
  execute(context: Context, result: MutationResult<AddedProjectItem>): StepDecision {
    const added: ProjectItemsReport = { ...report.get(context), addedItem: result.value };
    if (hasPendingFieldUpdate(added)) {
      report.set(context, { ...added, status: 'settingFields' });
      return goTo(new StepRef('SetGitHubProjectItemField'), fieldUpdateInput(added));
    }
    report.set(context, { ...added, status: 'readingItems' });
    return goTo(new StepRef('ListGitHubProjectItems'), projectItemPageRequest(added.input, ''));
  }
}

// dex:group group-id:field-updates group-label:"Field updates"
// dex:explanation text:"Record the updated field, then set the next requested field or read the item back."
/** Record one updated field, then set the next field or read the item back. */
export class RecordFieldUpdate implements Step<MutationResult<UpdatedProjectItemField>> {
  /** Stable Step identity. */ getStepType(): string { return 'RecordGitHubProjectFieldUpdate'; }
  /** Persist the updated field. */
  execute(context: Context, result: MutationResult<UpdatedProjectItemField>): StepDecision {
    const current = report.get(context);
    const updated: ProjectItemsReport = { ...current, updatedFields: [...current.updatedFields, result.value] };
    if (hasPendingFieldUpdate(updated)) {
      report.set(context, { ...updated, status: 'settingFields' });
      return goTo(new StepRef('SetGitHubProjectItemField'), fieldUpdateInput(updated));
    }
    report.set(context, { ...updated, status: 'readingItems' });
    return goTo(new StepRef('ListGitHubProjectItems'), projectItemPageRequest(updated.input, ''));
  }
}

// dex:group group-id:item-read-back group-label:"Item read-back"
// dex:explanation text:"Complete with the added item's values, or read the next page until the page budget runs out."
/** Complete with the added item, or read the next page. */
export class RecordProjectItems implements Step<QueryResult<ProjectItemPage>> {
  /** Stable Step identity. */ getStepType(): string { return 'RecordGitHubProjectItems'; }
  /** Find the added item on this page. */
  execute(context: Context, result: QueryResult<ProjectItemPage>): StepDecision {
    const current = report.get(context);
    const updated: ProjectItemsReport = { ...current, itemPagesRead: current.itemPagesRead + 1 };
    const item = findProjectItem(result.value.items ?? [], current.addedItem?.itemId ?? '');
    if (item) {
      const completed: ProjectItemsReport = { ...updated, item, status: 'completed' };
      report.set(context, completed);
      return gracefulComplete(completed);
    }
    if (result.value.nextCursor !== '' && updated.itemPagesRead < MaxProjectItemPages) {
      report.set(context, updated);
      return goTo(new StepRef('ListGitHubProjectItems'), projectItemPageRequest(current.input, result.value.nextCursor));
    }
    const notListed: ProjectItemsReport = { ...updated, status: 'itemNotListed' };
    report.set(context, notListed);
    return gracefulComplete(notListed);
  }
}

/** Report a requested field update without a recorded result. */
export function hasPendingFieldUpdate(current: ProjectItemsReport): boolean {
  return current.updatedFields.length < (current.input.fieldUpdates?.length ?? 0);
}

/** Map the first requested update that has no recorded result. */
export function fieldUpdateInput(current: ProjectItemsReport): SetProjectItemFieldInput {
  const update = current.input.fieldUpdates![current.updatedFields.length]!;
  return { ...update, owner: current.input.owner, projectNumber: current.input.projectNumber, itemId: current.addedItem?.itemId ?? '' };
}

/** Return the item with the given ID. */
export function findProjectItem(items: readonly ProjectItem[], itemId: string): ProjectItem | undefined {
  return items.find(item => item.itemId === itemId);
}

function projectItemPageRequest(input: ProjectItemsInput, cursor: string): ProjectItemPageRequest {
  return { owner: input.owner, projectNumber: input.projectNumber, ...(cursor ? { cursor } : {}) };
}
