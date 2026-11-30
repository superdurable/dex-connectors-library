// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  newMutationBranch,
  newMutationRetry,
  type Mutation,
  type MutationDefinition,
  type Failure,
  type MutationAttempt,
  type Call,
} from '@superdurable/connectors-sdk';
import { parseTree, type ParseError } from 'jsonc-parser';
import type { BasecampClient } from './client.js';
import * as definitions from './generated/definitions.js';
import * as models from './generated/models.js';
import { resourceID } from './resources.js';

/** Bind an absolute write and classify its provider acknowledgement across attempts. */
export function resourceAction<Input, Output>(
  client: BasecampClient,
  definition: MutationDefinition,
  method: string,
  request: (value: Input) => { path: string; body?: object; output: Output },
  empty: () => Output,
  branch: string,
  successStatus = 204,
  decode?: (input: Input, body: Uint8Array) => Output,
): Mutation<Input, Output> {
  return {
    definition: () => definition,
    idempotencyKey: (callId: string) => callId,
    async invoke(call: Call, input: Input): Promise<MutationAttempt<Output>> {
      const failure = (kind: Failure['kind'], message: string): Failure => ({
        kind,
        message,
        provider: 'basecamp',
        operation: definition.operation.operationId,
      });
      const failed = (id: string, kind: Failure['kind'], message: string) =>
        newMutationBranch(id, empty(), {}, failure(kind, message));
      const retry = (kind: Failure['kind'], message: string, delay = 0) =>
        newMutationRetry<Output>(failure(kind, message), delay);
      let selected: ReturnType<typeof request>;
      try {
        selected = request(input);
      } catch {
        return failed('defect', 'VALIDATION', `Invalid Basecamp input for ${definition.operation.operationId}`);
      }
      const response = await client.changeAccountResource(call, method, selected.path, selected.body);
      const repeated = call.context.attempt > 1;
      if (response.error === 'credential')
        return repeated
          ? retry('TRANSPORT', 'An earlier Basecamp write remains unconfirmed')
          : failed('defect', 'AUTHENTICATION', 'Basecamp credentials are unavailable');
      if (response.error === 'request' || response.error === 'refresh')
        return retry('TRANSPORT', 'Basecamp request failed');
      if (response.status === 429)
        return retry('RATE_LIMIT', 'Basecamp rate limited the request', response.retryAfterMs);
      if (response.status === 408 || response.status >= 500)
        return retry('AVAILABILITY', 'Basecamp is temporarily unavailable', response.retryAfterMs);
      if (response.error === 'tooLarge')
        return retry('RESPONSE_TOO_LARGE', 'Basecamp response exceeded the configured limit');
      if (response.status !== successStatus) {
        if (repeated || !isDefiniteRefusal(response.status, response.body))
          return retry('TRANSPORT', 'Basecamp write outcome is unknown');
        if (response.status === 404)
          return failed('notFound', 'NOT_FOUND', 'Basecamp resource does not exist');
        return failed('providerRejected', 'PROVIDER_REJECTION', 'Basecamp rejected the write');
      }
      if (successStatus === 204 && response.body.length)
        return retry('PROTOCOL', 'Basecamp returned an unexpected write response body');
      if (successStatus === 200) {
        const fields = rawEnvelope(response.body);
        if (
          fields?.get('success') === 'false' ||
          ['error', 'errors'].some((key) => hasContent(fields?.get(key)))
        )
          return retry('PROTOCOL', 'Basecamp write response is contradictory');
        if (decode) {
          try {
            return newMutationBranch(branch, decode(input, response.body), {});
          } catch {
            return retry('PROTOCOL', 'Basecamp returned an invalid updated resource');
          }
        }
      }
      return newMutationBranch(branch, selected.output, {});
    },
  };
}

function position(value: models.SignedInteger): models.SignedInteger {
  const integer = models.decodeSignedInteger(value);
  if (typeof integer === 'number' ? integer < 1 : integer.rawJSON.startsWith('-'))
    throw new RangeError('invalid position');
  return integer;
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Check whether the provider supplied unambiguous rejection evidence. */
export function isDefiniteRefusal(status: number, body: Uint8Array): boolean {
  if (!refusalStatuses.has(status)) return false;
  const envelope = rawEnvelope(body);
  if (!envelope || envelope.get('success') === 'true') return false;
  if (['data', 'result', 'results'].some((key) => hasContent(envelope.get(key)))) return false;
  return ['code', 'message', 'error', 'errors', 'errorInfo'].some((key) => {
    const value = envelope.get(key);
    return value !== '""' && hasContent(value);
  });
}

function hasContent(value: string | undefined): boolean {
  return value !== undefined && value !== 'null' && value !== '[]' && value !== '{}';
}

function rawEnvelope(body: Uint8Array): Map<string, string> | undefined {
  // Go tests refusal evidence against raw field bytes, including whitespace inside empty containers.
  const source = Buffer.from(body).toString('utf8');
  const errors: ParseError[] = [];
  try {
    const tree = parseTree(source, errors, { disallowComments: true, allowTrailingComma: false });
    if (!tree || tree.type !== 'object' || errors.length) return undefined;
    const fields = new Map<string, string>();
    for (const property of tree.children ?? []) {
      const [key, value] = property.children ?? [];
      if (!key || typeof key.value !== 'string' || !value) return undefined;
      fields.set(key.value, source.slice(value.offset, value.offset + value.length));
    }
    return fields;
  } catch {
    return undefined;
  }
}

/** Bind archiveProject to the configured Basecamp account API. */
export function archiveProject(
  client: BasecampClient,
): Mutation<models.GetProjectInput, models.ProjectActionResult> {
  return resourceAction<models.GetProjectInput, models.ProjectActionResult>(
    client,
    definitions.ArchiveProjectDefinition,
    'PUT',
    (value) => ({
      path: `/${resourceID(value.accountId)}/projects/${resourceID(value.projectId)}/status/archived.json`,
      output: { projectId: value.projectId, status: 'archived' },
    }),
    () => ({ projectId: '', status: '' }),
    'archived',
  );
}

/** Bind unarchiveProject to the configured Basecamp account API. */
export function unarchiveProject(
  client: BasecampClient,
): Mutation<models.GetProjectInput, models.ProjectActionResult> {
  return resourceAction<models.GetProjectInput, models.ProjectActionResult>(
    client,
    definitions.UnarchiveProjectDefinition,
    'PUT',
    (value) => ({
      path: `/${resourceID(value.accountId)}/projects/${resourceID(value.projectId)}/status/active.json`,
      output: { projectId: value.projectId, status: 'active' },
    }),
    () => ({ projectId: '', status: '' }),
    'active',
  );
}

/** Bind trashProject to the configured Basecamp account API. */
export function trashProject(
  client: BasecampClient,
): Mutation<models.GetProjectInput, models.ProjectActionResult> {
  return resourceAction<models.GetProjectInput, models.ProjectActionResult>(
    client,
    definitions.TrashProjectDefinition,
    'DELETE',
    (value) => ({
      path: `/${resourceID(value.accountId)}/projects/${resourceID(value.projectId)}.json`,
      output: { projectId: value.projectId, status: 'trashed' },
    }),
    () => ({ projectId: '', status: '' }),
    'trashed',
  );
}

/** Bind pinMessage to the configured Basecamp account API. */
export function pinMessage(
  client: BasecampClient,
): Mutation<models.GetMessageInput, models.MessageActionResult> {
  return resourceAction<models.GetMessageInput, models.MessageActionResult>(
    client,
    definitions.PinMessageDefinition,
    'POST',
    (value) => ({
      path: `/${resourceID(value.accountId)}/recordings/${resourceID(value.messageId)}/pin.json`,
      output: { messageId: value.messageId, status: 'pinned' },
    }),
    () => ({ messageId: '', status: '' }),
    'pinned',
  );
}

/** Bind unpinMessage to the configured Basecamp account API. */
export function unpinMessage(
  client: BasecampClient,
): Mutation<models.GetMessageInput, models.MessageActionResult> {
  return resourceAction<models.GetMessageInput, models.MessageActionResult>(
    client,
    definitions.UnpinMessageDefinition,
    'DELETE',
    (value) => ({
      path: `/${resourceID(value.accountId)}/recordings/${resourceID(value.messageId)}/pin.json`,
      output: { messageId: value.messageId, status: 'unpinned' },
    }),
    () => ({ messageId: '', status: '' }),
    'unpinned',
  );
}

/** Bind trashMessage to the configured Basecamp account API. */
export function trashMessage(
  client: BasecampClient,
): Mutation<models.GetMessageInput, models.MessageActionResult> {
  return resourceAction<models.GetMessageInput, models.MessageActionResult>(
    client,
    definitions.TrashMessageDefinition,
    'PUT',
    (value) => ({
      path: `/${resourceID(value.accountId)}/recordings/${resourceID(value.messageId)}/status/trashed.json`,
      output: { messageId: value.messageId, status: 'trashed' },
    }),
    () => ({ messageId: '', status: '' }),
    'trashed',
  );
}

/** Bind completeTodo to the configured Basecamp account API. */
export function completeTodo(client: BasecampClient): Mutation<models.GetTodoInput, models.TodoActionResult> {
  return resourceAction<models.GetTodoInput, models.TodoActionResult>(
    client,
    definitions.CompleteTodoDefinition,
    'POST',
    (value) => ({
      path: `/${resourceID(value.accountId)}/todos/${resourceID(value.todoId)}/completion.json`,
      output: { todoId: value.todoId, status: 'completed' },
    }),
    () => ({ todoId: '', status: '' }),
    'completed',
  );
}

/** Bind uncompleteTodo to the configured Basecamp account API. */
export function uncompleteTodo(
  client: BasecampClient,
): Mutation<models.GetTodoInput, models.TodoActionResult> {
  return resourceAction<models.GetTodoInput, models.TodoActionResult>(
    client,
    definitions.UncompleteTodoDefinition,
    'DELETE',
    (value) => ({
      path: `/${resourceID(value.accountId)}/todos/${resourceID(value.todoId)}/completion.json`,
      output: { todoId: value.todoId, status: 'active' },
    }),
    () => ({ todoId: '', status: '' }),
    'active',
  );
}

/** Bind trashTodo to the configured Basecamp account API. */
export function trashTodo(client: BasecampClient): Mutation<models.GetTodoInput, models.TodoActionResult> {
  return resourceAction<models.GetTodoInput, models.TodoActionResult>(
    client,
    definitions.TrashTodoDefinition,
    'PUT',
    (value) => ({
      path: `/${resourceID(value.accountId)}/recordings/${resourceID(value.todoId)}/status/trashed.json`,
      output: { todoId: value.todoId, status: 'trashed' },
    }),
    () => ({ todoId: '', status: '' }),
    'trashed',
  );
}

/** Bind trashTodoList to the configured Basecamp account API. */
export function trashTodoList(
  client: BasecampClient,
): Mutation<models.GetTodoListInput, models.TodoListActionResult> {
  return resourceAction<models.GetTodoListInput, models.TodoListActionResult>(
    client,
    definitions.TrashTodoListDefinition,
    'PUT',
    (value) => ({
      path: `/${resourceID(value.accountId)}/recordings/${resourceID(value.todoListId)}/status/trashed.json`,
      output: { todoListId: value.todoListId, status: 'trashed' },
    }),
    () => ({ todoListId: '', status: '' }),
    'trashed',
  );
}

/** Bind trashScheduleEntry to the configured Basecamp account API. */
export function trashScheduleEntry(
  client: BasecampClient,
): Mutation<models.GetScheduleEntryInput, models.ScheduleEntryActionResult> {
  return resourceAction<models.GetScheduleEntryInput, models.ScheduleEntryActionResult>(
    client,
    definitions.TrashScheduleEntryDefinition,
    'PUT',
    (value) => ({
      path: `/${resourceID(value.accountId)}/recordings/${resourceID(value.entryId)}/status/trashed.json`,
      output: { entryId: value.entryId, status: 'trashed' },
    }),
    () => ({ entryId: '', status: '' }),
    'trashed',
  );
}

/** Bind repositionTodo to the configured Basecamp account API. */
export function repositionTodo(
  client: BasecampClient,
): Mutation<models.RepositionTodoInput, models.TodoActionResult> {
  return resourceAction<models.RepositionTodoInput, models.TodoActionResult>(
    client,
    definitions.RepositionTodoDefinition,
    'PUT',
    (value) => ({
      path: `/${resourceID(value.accountId)}/todos/${resourceID(value.todoId)}/position.json`,
      body: {
        position: position(value.position),
        ...(value.parentId ? { parent_id: models.parseExactIntegerJSON(resourceID(value.parentId)) } : {}),
      },
      output: { todoId: value.todoId, status: 'repositioned' },
    }),
    () => ({ todoId: '', status: '' }),
    'repositioned',
  );
}

/** Bind repositionTodoList to the configured Basecamp account API. */
export function repositionTodoList(
  client: BasecampClient,
): Mutation<models.RepositionTodoListInput, models.TodoListActionResult> {
  return resourceAction<models.RepositionTodoListInput, models.TodoListActionResult>(
    client,
    definitions.RepositionTodoListDefinition,
    'PUT',
    (value) => ({
      path: `/${resourceID(value.accountId)}/todosets/todolists/${resourceID(value.todoListId)}/position.json`,
      body: { position: position(value.position) },
      output: { todoListId: value.todoListId, status: 'repositioned' },
    }),
    () => ({ todoListId: '', status: '' }),
    'repositioned',
  );
}
