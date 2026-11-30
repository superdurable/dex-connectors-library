// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  forceFail,
  goTo,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import * as basecamp from '@superdurable/connector-basecamp';

const ConnectionName = 'basecamp';

/** Identify an account resource and the change to apply. Positions are decimal strings. */
export interface ResourceActionRequest {
  operation: string;
  accountId: string;
  resourceId: string;
  position?: string;
  parentId?: string;
  personId?: string;
  name?: string;
  description?: string;
  subject?: string;
  content?: string;
}

// dex:group group-id:basecamp group-label:"Basecamp"
// dex:explanation text:"Select the requested change and identify the Basecamp resource."
class SelectAction implements Step<ResourceActionRequest> {
  readonly inputCodec = jsonCodec<ResourceActionRequest>();
  getStepType(): string {
    return 'SelectBasecampAction';
  }
  execute(_context: Context, input: ResourceActionRequest): StepDecision {
    const { operation, accountId, resourceId } = input;
    if (
      (operation === 'repositionTodo' || operation === 'repositionTodoList') &&
      (!input.position ||
        !/^[1-9][0-9]{0,18}$/.test(input.position) ||
        BigInt(input.position) > (1n << 63n) - 1n)
    )
      return forceFail('Supply a positive signed 64-bit decimal position');
    switch (operation) {
      case 'updateProject':
        return goTo(new StepRef('UpdateProject'), {
          accountId,
          projectId: resourceId,
          name: input.name ?? '',
          description: input.description ?? '',
        });
      case 'updateTodoList':
        return goTo(new StepRef('UpdateTodoList'), {
          accountId,
          todoListId: resourceId,
          name: input.name ?? '',
          description: input.description ?? '',
        });
      case 'updateMessage':
        return goTo(new StepRef('UpdateMessage'), {
          accountId,
          messageId: resourceId,
          subject: input.subject ?? '',
          content: input.content ?? '',
        });
      case 'publishMessage':
        return goTo(new StepRef('PublishMessage'), { accountId, messageId: resourceId });
      case 'grantProjectAccess':
        return goTo(new StepRef('GrantProjectAccess'), {
          accountId,
          projectId: resourceId,
          personId: input.personId ?? '',
        });
      case 'revokeProjectAccess':
        return goTo(new StepRef('RevokeProjectAccess'), {
          accountId,
          projectId: resourceId,
          personId: input.personId ?? '',
        });
      case 'archiveProject':
        return goTo(new StepRef('ArchiveProject'), { accountId, projectId: resourceId });
      case 'unarchiveProject':
        return goTo(new StepRef('UnarchiveProject'), { accountId, projectId: resourceId });
      case 'trashProject':
        return goTo(new StepRef('TrashProject'), { accountId, projectId: resourceId });
      case 'pinMessage':
        return goTo(new StepRef('PinMessage'), { accountId, messageId: resourceId });
      case 'unpinMessage':
        return goTo(new StepRef('UnpinMessage'), { accountId, messageId: resourceId });
      case 'trashMessage':
        return goTo(new StepRef('TrashMessage'), { accountId, messageId: resourceId });
      case 'completeTodo':
        return goTo(new StepRef('CompleteTodo'), { accountId, todoId: resourceId });
      case 'uncompleteTodo':
        return goTo(new StepRef('UncompleteTodo'), { accountId, todoId: resourceId });
      case 'trashTodo':
        return goTo(new StepRef('TrashTodo'), { accountId, todoId: resourceId });
      case 'trashTodoList':
        return goTo(new StepRef('TrashTodoList'), { accountId, todoListId: resourceId });
      case 'trashScheduleEntry':
        return goTo(new StepRef('TrashScheduleEntry'), { accountId, entryId: resourceId });
      case 'repositionTodo':
        return goTo(new StepRef('RepositionTodo'), {
          accountId,
          todoId: resourceId,
          position: basecamp.decodeSignedInteger(basecamp.parseExactIntegerJSON(input.position!)),
          parentId: input.parentId ?? '',
        });
      case 'repositionTodoList':
        return goTo(new StepRef('RepositionTodoList'), {
          accountId,
          todoListId: resourceId,
          position: basecamp.decodeSignedInteger(basecamp.parseExactIntegerJSON(input.position!)),
        });
      default:
        return forceFail('Unknown Basecamp resource action');
    }
  }
}

// dex:group group-id:basecamp group-label:"Basecamp"
// dex:explanation text:"Return the resource or membership confirmed by Basecamp."
class ReturnAction implements Step<MutationResult<unknown>> {
  getStepType(): string {
    return 'ReturnBasecampAction';
  }
  execute(_context: Context, result: MutationResult<unknown>): StepDecision {
    return gracefulComplete(result.value);
  }
}

/** Apply one requested action through the named Basecamp connection. */
export class ResourceActionFlow implements Flow<ResourceActionRequest> {
  constructor(private readonly connection: basecamp.Connection<basecamp.Operations>) {}
  getFlowType(): string {
    return 'BasecampResourceActionTypeScript';
  }
  getSteps(): StepList<ResourceActionRequest> {
    const connection = this.connection,
      complete = new StepRef('ReturnBasecampAction');
    return StepList.startStep(new SelectAction()).otherSteps(
      basecamp.newUpdateProjectStep<basecamp.UpdateProjectInput>({
        stepType: 'UpdateProject',
        inputCodec: jsonCodec<basecamp.UpdateProjectInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Update project in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        updated: complete,
      }),
      basecamp.newUpdateTodoListStep<basecamp.UpdateTodoListInput>({
        stepType: 'UpdateTodoList',
        inputCodec: jsonCodec<basecamp.UpdateTodoListInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Update todo list in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        updated: complete,
      }),
      basecamp.newUpdateMessageStep<basecamp.UpdateMessageInput>({
        stepType: 'UpdateMessage',
        inputCodec: jsonCodec<basecamp.UpdateMessageInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Update message in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        updated: complete,
      }),
      basecamp.newPublishMessageStep<basecamp.GetMessageInput>({
        stepType: 'PublishMessage',
        inputCodec: jsonCodec<basecamp.GetMessageInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Publish message in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        published: complete,
      }),
      basecamp.newGrantProjectAccessStep<basecamp.ProjectPersonAccessInput>({
        stepType: 'GrantProjectAccess',
        inputCodec: jsonCodec<basecamp.ProjectPersonAccessInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Grant project access in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        granted: complete,
      }),
      basecamp.newRevokeProjectAccessStep<basecamp.ProjectPersonAccessInput>({
        stepType: 'RevokeProjectAccess',
        inputCodec: jsonCodec<basecamp.ProjectPersonAccessInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Revoke project access in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        revoked: complete,
      }),
      basecamp.newArchiveProjectStep<basecamp.GetProjectInput>({
        stepType: 'ArchiveProject',
        inputCodec: jsonCodec<basecamp.GetProjectInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Archive project in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        archived: complete,
      }),
      basecamp.newUnarchiveProjectStep<basecamp.GetProjectInput>({
        stepType: 'UnarchiveProject',
        inputCodec: jsonCodec<basecamp.GetProjectInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Unarchive project in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        active: complete,
      }),
      basecamp.newTrashProjectStep<basecamp.GetProjectInput>({
        stepType: 'TrashProject',
        inputCodec: jsonCodec<basecamp.GetProjectInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Trash project in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        trashed: complete,
      }),
      basecamp.newPinMessageStep<basecamp.GetMessageInput>({
        stepType: 'PinMessage',
        inputCodec: jsonCodec<basecamp.GetMessageInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Pin message in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        pinned: complete,
      }),
      basecamp.newUnpinMessageStep<basecamp.GetMessageInput>({
        stepType: 'UnpinMessage',
        inputCodec: jsonCodec<basecamp.GetMessageInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Unpin message in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        unpinned: complete,
      }),
      basecamp.newTrashMessageStep<basecamp.GetMessageInput>({
        stepType: 'TrashMessage',
        inputCodec: jsonCodec<basecamp.GetMessageInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Trash message in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        trashed: complete,
      }),
      basecamp.newCompleteTodoStep<basecamp.GetTodoInput>({
        stepType: 'CompleteTodo',
        inputCodec: jsonCodec<basecamp.GetTodoInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Complete to-do in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        completed: complete,
      }),
      basecamp.newUncompleteTodoStep<basecamp.GetTodoInput>({
        stepType: 'UncompleteTodo',
        inputCodec: jsonCodec<basecamp.GetTodoInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Uncomplete to-do in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        active: complete,
      }),
      basecamp.newTrashTodoStep<basecamp.GetTodoInput>({
        stepType: 'TrashTodo',
        inputCodec: jsonCodec<basecamp.GetTodoInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Trash to-do in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        trashed: complete,
      }),
      basecamp.newTrashTodoListStep<basecamp.GetTodoListInput>({
        stepType: 'TrashTodoList',
        inputCodec: jsonCodec<basecamp.GetTodoListInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Trash to-do list in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        trashed: complete,
      }),
      basecamp.newTrashScheduleEntryStep<basecamp.GetScheduleEntryInput>({
        stepType: 'TrashScheduleEntry',
        inputCodec: jsonCodec<basecamp.GetScheduleEntryInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Trash schedule entry in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        trashed: complete,
      }),
      basecamp.newRepositionTodoStep<basecamp.RepositionTodoInput>({
        stepType: 'RepositionTodo',
        inputCodec: basecamp.exactIntegerJSONCodec<basecamp.RepositionTodoInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Reposition to-do in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        repositioned: complete,
      }),
      basecamp.newRepositionTodoListStep<basecamp.RepositionTodoListInput>({
        stepType: 'RepositionTodoList',
        inputCodec: basecamp.exactIntegerJSONCodec<basecamp.RepositionTodoListInput>(),
        annotations: {
          groupId: 'basecamp',
          groupLabel: 'Basecamp',
          explanation: 'Reposition to-do list in the selected account.',
        },
        connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input) => input,
        repositioned: complete,
      }),
      new ReturnAction(),
    );
  }
}
