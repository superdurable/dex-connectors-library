// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import {
  definitionMaxSends,
  newMutationBranch,
  newMutationRetry,
  newMutationUncertain,
  type Call,
  type Failure,
  type Mutation,
  type MutationDefinition,
} from '@superdurable/connectors-sdk';
import { MarkerSchema, newFence } from '@superdurable/connectors-sdk/singledispatch';
import type { BasecampClient, BasecampExchange } from './client.js';
import * as definitions from './generated/definitions.js';
import * as models from './generated/models.js';
import { isDefiniteRefusal } from './resource-actions.js';
import { validateText, numericResourceID, todoFields, scheduleFields } from './resource-changes.js';
import { resourceRecords } from './resource-json.js';
import * as resources from './resources.js';
import { resourceID } from './resources.js';

function hasValidCheckpoint(call: Call): boolean {
  // Earlier Basecamp workers stored one marker directly instead of a per-call map.
  try {
    if (!call.context.hasLastHeartbeatValue()) return true;
    let checkpoint: unknown = call.context.getLastHeartbeatValue();
    if (!checkpoint || typeof checkpoint !== 'object') return false;
    if ('singleDispatchMarkers' in checkpoint) {
      const entries = checkpoint.singleDispatchMarkers;
      if (!entries || typeof entries !== 'object' || Array.isArray(entries)) return false;
      if (!Object.hasOwn(entries, call.id)) return true;
      checkpoint = (entries as Record<string, unknown>)[call.id];
    }
    const parsed = MarkerSchema.safeParse(checkpoint);
    return parsed.success && parsed.data.callId === call.id;
  } catch {
    return false;
  }
}

function creation<Input, Output>(
  client: BasecampClient,
  definition: MutationDefinition,
  request: (input: Input) => { path: string; body: object },
  decode: (input: Input, body: Uint8Array) => Output,
  empty: () => Output,
  branch: string,
): Mutation<Input, Output> {
  return {
    definition: () => definition,
    idempotencyKey: (callId) => callId,
    async invoke(call: Call, input: Input) {
      const failure = (kind: Failure['kind'], message: string): Failure => ({
        provider: 'basecamp',
        operation: definition.operation.operationId,
        kind,
        message,
      });
      let selected: ReturnType<typeof request>;
      try {
        selected = request(input);
      } catch {
        return newMutationBranch(
          'defect',
          empty(),
          {},
          failure('VALIDATION', 'Invalid Basecamp creation input'),
        );
      }
      let fence;
      try {
        fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs ?? 0, {
          maxSends: definitionMaxSends(definition),
        });
      } catch {
        return newMutationBranch(
          'defect',
          empty(),
          {},
          failure('LOCAL_DEFECT', 'Basecamp dispatch checkpoint is unavailable'),
        );
      }
      if (!hasValidCheckpoint(call))
        return newMutationRetry<Output>(
          failure('TRANSPORT', 'Basecamp dispatch checkpoint could not be trusted'),
        );
      const decision = fence.decide();
      if (decision.kind === 'failClosed')
        return newMutationRetry<Output>(
          failure('TRANSPORT', 'Basecamp dispatch checkpoint could not be trusted'),
        );
      if (decision.kind === 'readBackRequired')
        return newMutationUncertain(
          empty(),
          failure('TRANSPORT', 'Basecamp creation could not be confirmed'),
          {},
        );
      let response: BasecampExchange;
      try {
        response = await fence.dispatch((signal) =>
          client.changeAccountResource(call, 'POST', selected.path, selected.body, signal),
        );
      } catch {
        return newMutationRetry<Output>(failure('AVAILABILITY', 'Basecamp dispatch was deferred'));
      }
      if (response.status === 429 || response.status === 503) {
        try {
          await fence.recordCanResend();
        } catch {
          return newMutationRetry<Output>(
            failure('AVAILABILITY', 'Basecamp resend checkpoint is unavailable'),
          );
        }
        return newMutationRetry<Output>(
          failure(
            response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
            'Basecamp temporarily rejected creation',
          ),
          response.retryAfterMs,
        );
      }
      if (response.error === 'credential') {
        if (decision.priorSendUpperBound)
          return newMutationRetry<Output>(
            failure('TRANSPORT', 'An earlier Basecamp write remains unconfirmed'),
          );
        return newMutationBranch(
          'defect',
          empty(),
          {},
          failure('AUTHENTICATION', 'Basecamp credentials are unavailable'),
        );
      }
      if (response.error || response.status === 408 || response.status >= 500)
        return newMutationRetry<Output>(
          failure('TRANSPORT', 'Basecamp creation outcome is unknown'),
          response.retryAfterMs,
        );
      if (response.status !== 201) {
        if (isDefiniteRefusal(response.status, response.body) && !decision.priorSendUpperBound) {
          try {
            await fence.recordCanResend();
          } catch {
            return newMutationRetry<Output>(
              failure('TRANSPORT', 'Basecamp rejection checkpoint is unavailable'),
            );
          }
          return newMutationBranch(
            'providerRejected',
            empty(),
            {},
            failure('PROVIDER_REJECTION', 'Basecamp rejected creation'),
          );
        }
        return newMutationRetry<Output>(failure('TRANSPORT', 'Basecamp creation outcome is unknown'));
      }
      try {
        return newMutationBranch(branch, decode(input, response.body), {});
      } catch {
        return newMutationRetry<Output>(
          failure('PROTOCOL', 'Basecamp returned an invalid creation acknowledgement'),
        );
      }
    },
  };
}

function validAtom(value: string): boolean {
  const specials = '()<>[]:;@,\\"';
  return (
    !!value &&
    !value.startsWith('.') &&
    !value.endsWith('.') &&
    !value.includes('..') &&
    Array.from(value).every((ch) =>
      ch.charCodeAt(0) > 126 ? ch.charCodeAt(0) !== 127 : ch.charCodeAt(0) >= 33 && !specials.includes(ch),
    )
  );
}
function validAddress(value: string): boolean {
  const [local, domain, ...rest] = value.split('@');
  if (!local || !domain || rest.length || !validAtom(local)) return false;
  if (domain.startsWith('[') && domain.endsWith(']'))
    return !domain.includes('%') && isIP(domain.slice(1, -1)) !== 0;
  return validAtom(domain);
}

/** Bind createProject with a persisted dispatch checkpoint. */
export function createProject(client: BasecampClient): Mutation<models.CreateProjectInput, models.Project> {
  return creation<models.CreateProjectInput, models.Project>(
    client,
    definitions.CreateProjectDefinition,
    (value) => {
      const account = resourceID(value.accountId);
      validateText(value.name, value.description ?? '', 10000);
      return {
        path: `/${account}/projects.json`,
        body: { name: value.name, ...(value.description && { description: value.description }) },
      };
    },
    (value, body) => {
      const result = resources.project(resourceRecords(body, 'projectDetails', false)[0]!, '');
      if (result.name !== value.name) throw new TypeError('Basecamp did not confirm resource creation');
      return result;
    },
    () => ({ id: '', name: '' }),
    'created',
  );
}

/** Bind createTodoList with a persisted dispatch checkpoint. */
export function createTodoList(
  client: BasecampClient,
): Mutation<models.CreateTodoListInput, models.TodoList> {
  return creation<models.CreateTodoListInput, models.TodoList>(
    client,
    definitions.CreateTodoListDefinition,
    (value) => {
      const account = resourceID(value.accountId);
      validateText(value.name, value.description ?? '', 10000);
      return {
        path: `/${account}/todosets/${resourceID(value.todoSetId)}/todolists.json`,
        body: { name: value.name, ...(value.description && { description: value.description }) },
      };
    },
    (value, body) => {
      const result = resources.todoList(resourceRecords(body, 'todoList', false)[0]!, '');
      if (result.name !== value.name) throw new TypeError('Basecamp did not confirm resource creation');
      return result;
    },
    () => ({ id: '', name: '' }),
    'created',
  );
}

/** Bind createTodo with a persisted dispatch checkpoint. */
export function createTodo(client: BasecampClient): Mutation<models.CreateTodoInput, models.Todo> {
  return creation<models.CreateTodoInput, models.Todo>(
    client,
    definitions.CreateTodoDefinition,
    (value) => {
      const account = resourceID(value.accountId);
      return {
        path: `/${account}/todolists/${resourceID(value.todoListId)}/todos.json`,
        body: todoFields(value),
      };
    },
    (value, body) => {
      const result = resources.todo(resourceRecords(body, 'todoDetails', false)[0]!, '');
      if (result.content !== value.content) throw new TypeError('Basecamp did not confirm resource creation');
      return result;
    },
    () => ({ id: '', content: '', completed: false }),
    'created',
  );
}

/** Bind createMessage with a persisted dispatch checkpoint. */
export function createMessage(client: BasecampClient): Mutation<models.CreateMessageInput, models.Message> {
  return creation<models.CreateMessageInput, models.Message>(
    client,
    definitions.CreateMessageDefinition,
    (value) => {
      const account = resourceID(value.accountId);
      validateText(value.subject, value.content ?? '', 100000);
      return {
        path: `/${account}/message_boards/${resourceID(value.messageBoardId)}/messages.json`,
        body: {
          subject: value.subject,
          status: value.publish ? 'active' : 'drafted',
          ...(value.content && { content: value.content }),
          ...(value.subscriberIds != null && { subscriptions: value.subscriberIds.map(numericResourceID) }),
        },
      };
    },
    (value, body) => {
      const result = resources.message(resourceRecords(body, 'message', false)[0]!, '');
      if (result.subject !== value.subject || result.status !== (value.publish ? 'active' : 'drafted'))
        throw new TypeError('Basecamp did not confirm resource creation');
      return result;
    },
    () => ({ id: '', subject: '', status: '' }),
    'created',
  );
}

/** Bind createScheduleEntry with a persisted dispatch checkpoint. */
export function createScheduleEntry(
  client: BasecampClient,
): Mutation<models.CreateScheduleEntryInput, models.ScheduleEntry> {
  return creation<models.CreateScheduleEntryInput, models.ScheduleEntry>(
    client,
    definitions.CreateScheduleEntryDefinition,
    (value) => {
      const account = resourceID(value.accountId);
      return {
        path: `/${account}/schedules/${resourceID(value.scheduleId)}/entries.json`,
        body: scheduleFields(value, value.draft ? 'drafted' : 'active'),
      };
    },
    (value, body) => {
      const result = resources.scheduleEntry(resourceRecords(body, 'scheduleEntry', false)[0]!, '');
      if (result.summary !== value.summary) throw new TypeError('Basecamp did not confirm resource creation');
      return result;
    },
    () => ({ id: '', summary: '', startsAt: '', endsAt: '' }),
    'created',
  );
}

/** Bind enrollPerson with a persisted dispatch checkpoint. */
export function enrollPerson(
  client: BasecampClient,
): Mutation<models.EnrollPersonInput, models.EnrollmentResult> {
  return creation<models.EnrollPersonInput, models.EnrollmentResult>(
    client,
    definitions.EnrollPersonDefinition,
    (value) => {
      const account = resourceID(value.accountId);
      validateText(value.name, '', 0);
      if (!validAddress(value.emailAddress)) throw new TypeError('invalid email address');
      return {
        path: `/${account}/account/enrollments/people.json`,
        body: {
          people: [{ name: value.name, email_address: value.emailAddress }],
          ...(value.projectIds?.length && { project_ids: value.projectIds.map(numericResourceID) }),
          ...(value.notify != null && { notify: value.notify }),
        },
      };
    },
    (value, body) => {
      const rows = resourceRecords(body, 'enrollment', true),
        row = rows[0];
      if (
        rows.length !== 1 ||
        !row ||
        row.name !== value.name ||
        (row.status !== 'created' && row.status !== 'existing')
      )
        throw new TypeError('invalid enrollment acknowledgement');
      return { person: resources.person(row, ''), status: row.status };
    },
    () => ({ person: { id: '', name: '' }, status: '' }),
    'enrolled',
  );
}
