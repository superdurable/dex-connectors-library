// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition, type Receipt,
} from '@superdurable/connectors-sdk';
import { encodeQueryValues } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import { identityPathSegment, type AmazonSESClient, type Exchange } from './client.js';
import * as contracts from './generated/definitions.js';
import type * as models from './generated/models.js';

type Kind = Failure['kind'];
type Document = Record<string, unknown>;
type Acknowledgement<T> = { value: T; id: string };
const identityPattern = /^[A-Za-z0-9._+@-]{1,254}(?![\s\S])/;
const namePattern = /^[A-Za-z0-9_-]{1,64}(?![\s\S])/;
const emailPattern = /^[^\t\n\f\r @]+@[^\t\n\f\r @]+\.[^\t\n\f\r @]+(?![\s\S])/;
const identitiesPath = '/v2/email/identities';
const templatesPath = '/v2/email/templates';
const customTemplatesPath = '/v2/email/custom-verification-email-templates';
const outboundPath = '/v2/email/outbound-emails';
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const verificationStatuses = new Set(['PENDING', 'SUCCESS', 'FAILED', 'TEMPORARY_FAILURE', 'NOT_STARTED']);
const emptyEmail = (): models.SentEmail => ({ messageId: '' });
const emptyTemplate = (): models.EmailTemplate => ({ name: '', content: { subject: '' } });
const emptyVerification = (): models.CustomVerificationEmailTemplate => ({
  name: '', fromEmailAddress: '', subject: '', content: '', successRedirectionURL: '', failureRedirectionURL: '',
});
const htmlEscapes: Record<string, string> = {
  '<': '\\u003c', '>': '\\u003e', '&': '\\u0026', '\u2028': '\\u2028', '\u2029': '\\u2029',
};

abstract class SESQuery<Input, Output> implements Query<Input, Output> {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the provider client. */
  constructor(protected readonly client: AmazonSESClient) {}
  /** Return the generated query definition. */
  definition(): QueryDefinition { return this.contract; }
  /** Run the query against SES. */
  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;
}

abstract class SESMutation<Input, Output> implements Mutation<Input, Output> {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the provider client. */
  constructor(protected readonly client: AmazonSESClient) {}
  /** Return the generated mutation definition. */
  definition(): MutationDefinition { return this.contract; }
  /** Use the same invocation identity across all attempts. */
  idempotencyKey(callID: string): string { return callID; }
  /** Run the mutation against SES. */
  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;
}

/** Create an SES identity and return its verification metadata. */
export class CreateEmailIdentityOperation extends SESMutation<models.CreateEmailIdentityInput, models.CreatedEmailIdentity> {
  protected readonly contract = contracts.CreateEmailIdentityDefinition;
  /** Submit a fenced identity request. */
  async invoke(call: Call, input: models.CreateEmailIdentityInput): Promise<MutationAttempt<models.CreatedEmailIdentity>> {
    const name = input.emailIdentity;
    const empty: models.CreatedEmailIdentity = { name: '', identityType: '', verifiedForSending: false };
    if (!identityPattern.test(name)) return defect(call, empty, 'SES email identity name is invalid');
    return limited(this.client, call, this.contract, identitiesPath, { EmailIdentity: name }, 'created',
      empty, empty, value => createdIdentity(name, value), 'identity creation');
  }
}

/** List one regional SES identity page. */
export class ListEmailIdentitiesOperation extends SESQuery<models.ListEmailIdentitiesInput, models.EmailIdentityPage> {
  protected readonly contract = contracts.ListEmailIdentitiesDefinition;
  /** Return one identity page and its continuation token. */
  async invoke(call: Call, input: models.ListEmailIdentitiesInput): Promise<QueryAttempt<models.EmailIdentityPage>> {
    const empty: models.EmailIdentityPage = { identities: [] };
    const count = input.pageSize || 100;
    const token = input.nextToken ?? '';
    if (!validPage(count, token, 1000)) return queryDefect(call, empty, 'SES identity page size or token is invalid');
    const payload = { ...(token ? { NextToken: token } : {}), PageSize: count };
    return read(this.client, call, '/v2/email/list-identities', empty, 'page', value => {
      const { items, nextToken } = page(value, 'EmailIdentities', count);
      const identities = items.map(item => {
        const name = text(item, 'IdentityName');
        const identityType = text(item, 'IdentityType');
        const verificationStatus = text(item, 'VerificationStatus');
        if (!identityPattern.test(name) || !['EMAIL_ADDRESS', 'DOMAIN'].includes(identityType) ||
          !verificationStatuses.has(verificationStatus)) throw new TypeError('invalid identity');
        return { name, identityType, verificationStatus, sendingEnabled: flag(item, 'SendingEnabled') };
      });
      return { identities, ...nextToken };
    }, { payload });
  }
}

/** Delete a regional SES identity. */
export class DeleteEmailIdentityOperation extends SESMutation<models.DeleteEmailIdentityInput, models.DeletedEmailIdentity> {
  protected readonly contract = contracts.DeleteEmailIdentityDefinition;
  /** Treat an absent identity as deleted. */
  async invoke(call: Call, input: models.DeleteEmailIdentityInput): Promise<MutationAttempt<models.DeletedEmailIdentity>> {
    const name = input.emailIdentity;
    if (!identityPattern.test(name)) return defect(call, { name: '' }, 'SES email identity name is invalid');
    const value = { name };
    return safeWrite(this.client, call, 'DELETE', identitiesPath + '/' + identityPathSegment(name), 'deleted',
      value, value, name, { accepted: [200, 204, 404] });
  }
}

/** Send one simple text email with a bounded number of possible sends. */
export class SendEmailOperation extends SESMutation<models.SendEmailInput, models.SentEmail> {
  protected readonly contract = contracts.SendEmailDefinition;
  /** Return the provider message ID when SES acknowledges the email. */
  async invoke(call: Call, input: models.SendEmailInput): Promise<MutationAttempt<models.SentEmail>> {
    if (!emailPattern.test(input.fromEmailAddress) || !emailPattern.test(input.toEmailAddress) ||
      !validSubject(input.subject) || !input.textBody || !isValidUTF8(input.textBody) || size(input.textBody) > 100 * 1024)
      return defect(call, emptyEmail(), 'SES sender, recipient, subject, or text body is invalid');
    const payload = {
      FromEmailAddress: input.fromEmailAddress, Destination: { ToAddresses: [input.toEmailAddress] },
      Content: { Simple: { Subject: { Data: input.subject, Charset: 'UTF-8' },
        Body: { Text: { Data: input.textBody, Charset: 'UTF-8' } } } },
    };
    return limited(this.client, call, this.contract, outboundPath, payload, 'sent',
      emptyEmail(), emptyEmail(), sent, 'send', true);
  }
}

/** Create a named SES email template with bounded dispatch. */
export class CreateEmailTemplateOperation extends SESMutation<models.CreateEmailTemplateInput, models.EmailTemplate> {
  protected readonly contract = contracts.CreateEmailTemplateDefinition;
  /** Return the submitted template when SES acknowledges creation. */
  async invoke(call: Call, input: models.CreateEmailTemplateInput): Promise<MutationAttempt<models.EmailTemplate>> {
    if (!namePattern.test(input.templateName) || !validContent(input.content))
      return defect(call, emptyTemplate(), 'SES template name or content is invalid');
    const value = { name: input.templateName, content: input.content };
    const payload = { TemplateName: value.name, TemplateContent: contentWire(value.content) };
    return limited(this.client, call, this.contract, templatesPath, payload, 'created', emptyTemplate(),
      value, () => ({ value, id: value.name }), 'template creation', true);
  }
}

/** Read one named SES template. */
export class GetEmailTemplateOperation extends SESQuery<models.GetEmailTemplateInput, models.EmailTemplate> {
  protected readonly contract = contracts.GetEmailTemplateDefinition;
  /** Return the stored template or route an absent name to missing. */
  async invoke(call: Call, input: models.GetEmailTemplateInput): Promise<QueryAttempt<models.EmailTemplate>> {
    const name = input.templateName;
    if (!namePattern.test(name)) return queryDefect(call, emptyTemplate(), 'SES template name is invalid');
    return read(this.client, call, templatesPath + '/' + name, emptyTemplate(), 'found', value => {
      const wire = object(value);
      const returned = text(wire, 'TemplateName');
      if (returned && returned !== name) throw new TypeError('SES returned another template');
      const fields = object(wire.TemplateContent);
      const subject = text(fields, 'Subject');
      const body = text(fields, 'Text');
      const html = text(fields, 'Html');
      const content = { subject, ...(body ? { text: body } : {}), ...(html ? { html } : {}) };
      if (!validContent(content)) throw new TypeError('SES returned invalid template content');
      return { name, content };
    }, { missing: true });
  }
}

/** List one page of SES email template metadata. */
export class ListEmailTemplatesOperation extends SESQuery<models.ListEmailTemplatesInput, models.EmailTemplatePage> {
  protected readonly contract = contracts.ListEmailTemplatesDefinition;
  /** Return template names and UTC creation times. */
  async invoke(call: Call, input: models.ListEmailTemplatesInput): Promise<QueryAttempt<models.EmailTemplatePage>> {
    const empty: models.EmailTemplatePage = { templates: [] };
    const count = input.pageSize || 10;
    const token = input.nextToken ?? '';
    if (!validPage(count, token, 100)) return queryDefect(call, empty, 'SES template page size or token is invalid');
    return read(this.client, call, pagePath(templatesPath, count, token), empty, 'page', value => {
      const { items, nextToken } = page(value, 'TemplatesMetadata', count);
      const templates = items.map(item => {
        const name = text(item, 'TemplateName');
        const timestamp = item.CreatedTimestamp;
        if (!namePattern.test(name) || typeof timestamp !== 'number' || !(timestamp > 0 && timestamp <= 1e11))
          throw new TypeError('SES returned invalid template metadata');
        const createdAt = new Date(Math.trunc(timestamp) * 1000).toISOString().replace('.000Z', 'Z');
        return { name, createdAt };
      });
      return { templates, ...nextToken };
    });
  }
}

/** Replace the content of a named SES email template. */
export class UpdateEmailTemplateOperation extends SESMutation<models.UpdateEmailTemplateInput, models.EmailTemplate> {
  protected readonly contract = contracts.UpdateEmailTemplateDefinition;
  /** Return the replacement when SES acknowledges the write. */
  async invoke(call: Call, input: models.UpdateEmailTemplateInput): Promise<MutationAttempt<models.EmailTemplate>> {
    if (!namePattern.test(input.templateName) || !validContent(input.content))
      return defect(call, emptyTemplate(), 'SES template name or content is invalid');
    const value = { name: input.templateName, content: input.content };
    return safeWrite(this.client, call, 'PUT', templatesPath + '/' + value.name, 'updated',
      emptyTemplate(), value, value.name, { payload: { TemplateContent: contentWire(value.content) } });
  }
}

/** Delete a named SES email template. */
export class DeleteEmailTemplateOperation extends SESMutation<models.DeleteEmailTemplateInput, models.DeletedEmailTemplate> {
  protected readonly contract = contracts.DeleteEmailTemplateDefinition;
  /** Treat a missing template as deleted. */
  async invoke(call: Call, input: models.DeleteEmailTemplateInput): Promise<MutationAttempt<models.DeletedEmailTemplate>> {
    return deleteTemplate(this.client, call, templatesPath, input.templateName);
  }
}

/** Send one templated email with a bounded number of possible sends. */
export class SendTemplatedEmailOperation extends SESMutation<models.SendTemplatedEmailInput, models.SentEmail> {
  protected readonly contract = contracts.SendTemplatedEmailDefinition;
  /** Return the message ID from an acknowledged templated send. */
  async invoke(call: Call, input: models.SendTemplatedEmailInput): Promise<MutationAttempt<models.SentEmail>> {
    const data = Object.entries(input.templateData ?? {});
    if (!emailPattern.test(input.fromEmailAddress) || !emailPattern.test(input.toEmailAddress) ||
      !namePattern.test(input.templateName) || data.length > 100 ||
      data.some(([key, value]) => !isValidUTF8(key) || !isValidUTF8(value)))
      return defect(call, emptyEmail(), 'SES sender, recipient, template name, or data is invalid');
    data.sort(([left], [right]) => Buffer.compare(Buffer.from(left), Buffer.from(right)));
    const templateData = '{' + data.map(([key, value]) => json(key) + ':' + json(value)).join(',') + '}';
    if (size(templateData) > 100 * 1024) return defect(call, emptyEmail(), 'SES template data exceeds 100 KiB');
    const payload = {
      FromEmailAddress: input.fromEmailAddress, Destination: { ToAddresses: [input.toEmailAddress] },
      Content: { Template: { TemplateName: input.templateName, TemplateData: templateData } },
    };
    return limited(this.client, call, this.contract, outboundPath, payload, 'sent',
      emptyEmail(), emptyEmail(), sent, 'templated send', true);
  }
}

/** Create a custom SES verification template with bounded dispatch. */
export class CreateCustomVerificationEmailTemplateOperation extends SESMutation<
  models.CreateCustomVerificationEmailTemplateInput, models.CustomVerificationEmailTemplate
> {
  protected readonly contract = contracts.CreateCustomVerificationEmailTemplateDefinition;
  /** Return the verification template when SES acknowledges creation. */
  async invoke(call: Call, input: models.CreateCustomVerificationEmailTemplateInput): Promise<MutationAttempt<models.CustomVerificationEmailTemplate>> {
    const value = input.template;
    if (!validVerification(value)) return defect(call, emptyVerification(), 'SES verification template is invalid');
    return limited(this.client, call, this.contract, customTemplatesPath, verificationWire(value, true), 'created',
      emptyVerification(), value, () => ({ value, id: value.name }), 'verification template creation', true);
  }
}

/** Read one named custom SES verification template. */
export class GetCustomVerificationEmailTemplateOperation extends SESQuery<
  models.GetCustomVerificationEmailTemplateInput, models.CustomVerificationEmailTemplate
> {
  protected readonly contract = contracts.GetCustomVerificationEmailTemplateDefinition;
  /** Return the saved template or route an absent name to missing. */
  async invoke(call: Call, input: models.GetCustomVerificationEmailTemplateInput): Promise<QueryAttempt<models.CustomVerificationEmailTemplate>> {
    const name = input.templateName;
    if (!namePattern.test(name)) return queryDefect(call, emptyVerification(), 'SES template name is invalid');
    return read(this.client, call, customTemplatesPath + '/' + name, emptyVerification(), 'found', value => {
      const wire = object(value);
      const returned = text(wire, 'TemplateName');
      if (returned && returned !== name) throw new TypeError('SES returned another template');
      const template = { ...verificationSummary(wire, name), content: text(wire, 'TemplateContent') };
      if (!validVerification(template)) throw new TypeError('SES returned invalid verification template content');
      return template;
    }, { missing: true });
  }
}

/** List one page of custom SES verification template summaries. */
export class ListCustomVerificationEmailTemplatesOperation extends SESQuery<
  models.ListCustomVerificationEmailTemplatesInput, models.CustomVerificationEmailTemplatePage
> {
  protected readonly contract = contracts.ListCustomVerificationEmailTemplatesDefinition;
  /** Return template metadata and the continuation token. */
  async invoke(call: Call, input: models.ListCustomVerificationEmailTemplatesInput): Promise<QueryAttempt<models.CustomVerificationEmailTemplatePage>> {
    const empty: models.CustomVerificationEmailTemplatePage = { templates: [] };
    const count = input.pageSize || 10;
    const token = input.nextToken ?? '';
    if (!validPage(count, token, 50)) return queryDefect(call, empty, 'SES template page size or token is invalid');
    return read(this.client, call, pagePath(customTemplatesPath, count, token), empty, 'page', value => {
      const { items, nextToken } = page(value, 'CustomVerificationEmailTemplates', count);
      const templates = items.map(item => {
        const entry = verificationSummary(item, text(item, 'TemplateName'));
        if (!namePattern.test(entry.name) || !emailPattern.test(entry.fromEmailAddress))
          throw new TypeError('SES returned invalid verification template metadata');
        return entry;
      });
      return { templates, ...nextToken };
    });
  }
}

/** Replace a custom SES verification template. */
export class UpdateCustomVerificationEmailTemplateOperation extends SESMutation<
  models.UpdateCustomVerificationEmailTemplateInput, models.CustomVerificationEmailTemplate
> {
  protected readonly contract = contracts.UpdateCustomVerificationEmailTemplateDefinition;
  /** Return the replacement when SES acknowledges the write. */
  async invoke(call: Call, input: models.UpdateCustomVerificationEmailTemplateInput): Promise<MutationAttempt<models.CustomVerificationEmailTemplate>> {
    const value = input.template;
    if (!validVerification(value)) return defect(call, emptyVerification(), 'SES verification template is invalid');
    return safeWrite(this.client, call, 'PUT', customTemplatesPath + '/' + value.name, 'updated',
      emptyVerification(), value, value.name, { payload: verificationWire(value, false) });
  }
}

/** Delete a named custom SES verification template. */
export class DeleteCustomVerificationEmailTemplateOperation extends SESMutation<
  models.DeleteCustomVerificationEmailTemplateInput, models.DeletedEmailTemplate
> {
  protected readonly contract = contracts.DeleteCustomVerificationEmailTemplateDefinition;
  /** Treat a missing template as deleted. */
  async invoke(call: Call, input: models.DeleteCustomVerificationEmailTemplateInput): Promise<MutationAttempt<models.DeletedEmailTemplate>> {
    return deleteTemplate(this.client, call, customTemplatesPath, input.templateName);
  }
}

/** Send a custom SES verification email with bounded dispatch. */
export class SendCustomVerificationEmailOperation extends SESMutation<models.SendCustomVerificationEmailInput, models.SentEmail> {
  protected readonly contract = contracts.SendCustomVerificationEmailDefinition;
  /** Return the message ID from an acknowledged verification send. */
  async invoke(call: Call, input: models.SendCustomVerificationEmailInput): Promise<MutationAttempt<models.SentEmail>> {
    const name = input.configurationSetName ?? '';
    if (!emailPattern.test(input.emailAddress) || !namePattern.test(input.templateName) || !isValidUTF8(name) || size(name) > 64)
      return defect(call, emptyEmail(), 'SES verification recipient, template, or configuration set is invalid');
    const payload = { EmailAddress: input.emailAddress, TemplateName: input.templateName,
      ...(name ? { ConfigurationSetName: name } : {}) };
    return limited(this.client, call, this.contract, '/v2/email/outbound-custom-verification-emails', payload, 'sent',
      emptyEmail(), emptyEmail(), sent, 'verification send', true);
  }
}

interface ReadOptions {
  missing?: boolean;
  payload?: Document;
}

async function read<T>(client: AmazonSESClient, call: Call, path: string, empty: T, branch: string,
  decode: (value: unknown) => T, options: ReadOptions = {}): Promise<QueryAttempt<T>> {
  const response = await client.request(call, options.payload ? 'POST' : 'GET', path,
    options.payload ? json(options.payload) : undefined);
  if (response.error === 'credential') return newQueryBranch('defect', empty, {},
    failure(call, 'AUTHENTICATION', 'SES credentials are unavailable'));
  if (response.error === 'request') return newQueryRetry(failure(call, 'TRANSPORT', 'SES query request failed'));
  if (transient(response.status)) return newQueryRetry(
    failure(call, retryKind(response.status), 'SES request is temporarily unavailable'), response.retryAfterMs);
  if (options.missing && response.status === 404) return newQueryBranch('missing', empty);
  if (response.status !== 200) return newQueryBranch('providerRejected', empty, {},
    failure(call, 'PROVIDER_REJECTION', `SES rejected HTTP ${response.status}`));
  if (response.error === 'tooLarge') return newQueryBranch('invalidResponse', empty, {},
    failure(call, 'RESPONSE_TOO_LARGE', 'SES response exceeded the configured limit'));
  if (response.error) return newQueryRetry(failure(call, 'TRANSPORT', 'SES response was interrupted'));
  try { return newQueryBranch(branch, decode(parse(response.body))); }
  catch { return newQueryBranch('invalidResponse', empty, {}, failure(call, 'PROTOCOL', 'SES returned invalid JSON')); }
}

interface WriteOptions {
  payload?: Document;
  accepted?: readonly number[];
}

async function safeWrite<T>(client: AmazonSESClient, call: Call, method: string, path: string, branch: string,
  empty: T, value: T, id: string, options: WriteOptions = {}): Promise<MutationAttempt<T>> {
  const response = await client.request(call, method, path, options.payload ? json(options.payload) : undefined);
  const attempt = call.context.attempt ?? 1;
  if (response.error === 'credential') {
    const error = failure(call, 'AUTHENTICATION', 'SES credentials are unavailable');
    return attempt > 1 ? newMutationRetry(error) : newMutationBranch('defect', empty, {}, error);
  }
  if (response.error === 'request') return retry(call, 'TRANSPORT', 'SES request failed');
  if (transient(response.status)) return retry(call, retryKind(response.status), 'SES request is temporarily unavailable', response.retryAfterMs);
  if (!response.error && (options.accepted ?? [200]).includes(response.status))
    return newMutationBranch(branch, value, receipt(call, id));
  if (attempt === 1 && definiteRefusal(response))
    return mutationBranch(call, empty, 'providerRejected', 'PROVIDER_REJECTION', `SES rejected HTTP ${response.status}`);
  return retry(call, 'TRANSPORT', 'SES write outcome is unknown');
}

function deleteTemplate(client: AmazonSESClient, call: Call, path: string, name: string): Promise<MutationAttempt<models.DeletedEmailTemplate>> {
  const empty = { name: '' };
  if (!namePattern.test(name)) return Promise.resolve(defect(call, empty, 'SES template name is invalid'));
  return safeWrite(client, call, 'DELETE', path + '/' + name, 'deleted', empty, { name }, name, { accepted: [200, 404] });
}

async function limited<T>(client: AmazonSESClient, call: Call, contract: MutationDefinition, path: string,
  payload: Document, branch: string, empty: T, uncertain: T, decode: (value: Uint8Array) => Acknowledgement<T>,
  subject: string, reflectedIsProtocol = false): Promise<MutationAttempt<T>> {
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(contract);
  let fence: ReturnType<typeof newFence>;
  try { fence = newFence(call, contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
  catch { return mutationBranch(call, empty, 'defect', 'LOCAL_DEFECT', `SES ${subject} fence could not be initialized`); }
  const decision = await fence.decide();
  if (decision.kind === 'failClosed') return retry(call, 'AVAILABILITY', `SES ${subject} checkpoint is unavailable`);
  if (decision.kind === 'readBackRequired') return newMutationUncertain(uncertain,
    failure(call, 'TRANSPORT', `SES ${subject} could not be confirmed after the send cap`));
  const priorSends = decision.priorSendUpperBound ?? 0;
  const credentials = await client.signingCredentials(call);
  if (!credentials) {
    try { await fence.recordNotSent(); }
    catch (error) {
      if (!(error instanceof DispatchNotAllowedError)) return retry(call, 'AVAILABILITY', 'SES unsent checkpoint could not be recorded');
    }
    if (priorSends) return retry(call, 'AUTHENTICATION', 'SES credentials are unavailable after an earlier send');
    return mutationBranch(call, empty, 'defect', 'AUTHENTICATION', 'SES credentials are unavailable or invalid');
  }

  const unknown = (kind: Kind, message: string): MutationAttempt<T> => priorSends + 1 >= maxSends
    ? newMutationUncertain(uncertain, failure(call, kind, message)) : retry(call, kind, message);
  let response: Exchange;
  try { response = await fence.dispatch(signal => client.request(call, 'POST', path, json(payload), signal, credentials)); }
  catch (error) {
    if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError)
      return retry(call, 'AVAILABILITY', `SES ${subject} dispatch checkpoint is unavailable`);
    return unknown('TRANSPORT', `SES ${subject} outcome is unknown`);
  }

  if (response.status === 429 || response.status === 503) {
    try { await fence.recordCanResend(); }
    catch { return retry(call, 'AVAILABILITY', 'SES resend checkpoint could not be recorded'); }
    return retry(call, retryKind(response.status), 'SES asked the connector to retry', response.retryAfterMs);
  }
  if (response.error === 'credential' && reflectedIsProtocol)
    return unknown('PROTOCOL', 'SES response repeated a credential');
  if (response.error || response.status === 408 || response.status >= 500)
    return unknown('TRANSPORT', `SES ${subject} outcome is unknown`);
  if (response.status !== 200) {
    if (priorSends || !definiteRefusal(response)) return unknown('TRANSPORT', `SES ${subject} response is inconclusive`);
    try { await fence.recordCanResend(); }
    catch { return retry(call, 'AVAILABILITY', 'SES refusal checkpoint is unavailable'); }
    return mutationBranch(call, empty, 'providerRejected', 'PROVIDER_REJECTION', `SES rejected ${subject}`);
  }
  try {
    const { value, id } = decode(response.body);
    return newMutationBranch(branch, value, receipt(call, id));
  } catch { return unknown('PROTOCOL', `SES ${subject} response is invalid`); }
}

function createdIdentity(name: string, body: Uint8Array): Acknowledgement<models.CreatedEmailIdentity> {
  const wire = object(parse(body));
  const identityType = text(wire, 'IdentityType');
  const attributes = object(wire.DkimAttributes ?? {});
  const tokens = attributes.Tokens ?? [];
  if (!['DOMAIN', 'EMAIL_ADDRESS'].includes(identityType) || !Array.isArray(tokens) || tokens.length > 3 ||
    tokens.some(token => typeof token !== 'string' || !token || size(token) > 256))
    throw new TypeError('SES returned invalid identity creation metadata');
  const verifiedForSending = flag(wire, 'VerifiedForSendingStatus');
  return { id: name, value: { name, identityType, verifiedForSending, ...(tokens.length ? { dkimTokens: tokens } : {}) } };
}

function sent(body: Uint8Array): Acknowledgement<models.SentEmail> {
  const id = text(object(parse(body)), 'MessageId');
  if (!id || size(id) > 512) throw new TypeError('SES returned an invalid message ID');
  return { id, value: { messageId: id } };
}

function validVerification(value: models.CustomVerificationEmailTemplate): boolean {
  return namePattern.test(value.name) && emailPattern.test(value.fromEmailAddress) && validSubject(value.subject) &&
    Boolean(value.content && isValidUTF8(value.content) && size(value.content) < 10 * 1024 * 1024 &&
      [value.successRedirectionURL, value.failureRedirectionURL].every(absoluteURL));
}

function absoluteURL(value: string): boolean {
  if (!/^https?:\/\/[^/?#]+/i.test(value) ||
    [...value].some(character => character.charCodeAt(0) < 32 || character.charCodeAt(0) === 127)) return false;
  try {
    const parsed = new URL(value);
    return Boolean(parsed.host && ['https:', 'http:'].includes(parsed.protocol));
  } catch { return false; }
}

function validContent(value: models.EmailTemplateContent): boolean {
  const parts = [value.text ?? '', value.html ?? ''];
  return validSubject(value.subject) && parts.some(Boolean) && parts.every(part => isValidUTF8(part) && size(part) <= 100 * 1024);
}

function validSubject(value: string): boolean {
  return Boolean(value && isValidUTF8(value) && size(value) <= 998 && !/[\r\n]/.test(value));
}

function verificationSummary(item: Document, name: string): models.CustomVerificationEmailTemplateSummary {
  return { name, fromEmailAddress: text(item, 'FromEmailAddress'), subject: text(item, 'TemplateSubject'),
    successRedirectionURL: text(item, 'SuccessRedirectionURL'), failureRedirectionURL: text(item, 'FailureRedirectionURL') };
}

function verificationWire(value: models.CustomVerificationEmailTemplate, includeName: boolean): Document {
  return { ...(includeName ? { TemplateName: value.name } : {}), FromEmailAddress: value.fromEmailAddress,
    TemplateSubject: value.subject, TemplateContent: value.content, SuccessRedirectionURL: value.successRedirectionURL,
    FailureRedirectionURL: value.failureRedirectionURL };
}

function contentWire(value: models.EmailTemplateContent): Document {
  return { Subject: value.subject, ...(value.text ? { Text: value.text } : {}), ...(value.html ? { Html: value.html } : {}) };
}

function json(value: unknown): string {
  return JSON.stringify(value).replace(/[<>&\u2028\u2029]/g, character => htmlEscapes[character]!);
}

function parse(body: Uint8Array): unknown { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; }

function validPage(count: number, token: string, maximum: number): boolean {
  return Number.isInteger(count) && count >= 1 && count <= maximum && isValidUTF8(token) && size(token) <= 4096 && !/[\r\n]/.test(token);
}

function pagePath(path: string, count: number, token: string): string {
  return path + '?' + encodeQueryValues({ PageSize: [String(count)], ...(token ? { NextToken: [token] } : {}) });
}

function page(value: unknown, key: string, count: number) {
  const response = object(value);
  const items = response[key];
  const token = text(response, 'NextToken');
  if (!Array.isArray(items) || items.length > count || size(token) > 4096) throw new TypeError('SES returned invalid page');
  return { items: items.map(object), nextToken: token ? { nextToken: token } : {} };
}

function object(value: unknown): Document {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) throw new TypeError('SES response is missing an object');
  return value as Document;
}

function text(value: Document, key: string): string {
  const item = value[key] ?? '';
  if (typeof item !== 'string') throw new TypeError('SES returned invalid text');
  return item;
}

function flag(value: Document, key: string): boolean {
  const item = value[key] ?? false;
  if (typeof item !== 'boolean') throw new TypeError('SES returned an invalid boolean');
  return item;
}

function size(value: string): number { return Buffer.byteLength(value); }

function isValidUTF8(value: string): boolean { return !/[\uD800-\uDFFF]/u.test(value); }

function transient(status: number): boolean { return status === 408 || status === 429 || status >= 500; }

function retryKind(status: number): Kind { return status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY'; }

function definiteRefusal(response: Exchange): boolean {
  if (!refusalStatuses.has(response.status)) return false;
  try {
    const wire = object(parse(response.body));
    const type = text(wire, '__type');
    const code = text(wire, 'code');
    return Boolean(type || code);
  } catch { return false; }
}

function failure(call: Call, kind: Kind, message: string): Failure {
  return { provider: 'amazon-ses', operation: call.operation.operationId, kind, message };
}

function receipt(call: Call, id: string): Partial<Receipt> {
  return { provider: 'amazon-ses', callId: call.id, providerObjectId: id,
    ...(call.idempotencyKey ? { idempotencyKey: call.idempotencyKey } : {}) };
}

function queryDefect<T>(call: Call, empty: T, message: string): QueryAttempt<T> {
  return newQueryBranch('defect', empty, {}, failure(call, 'VALIDATION', message));
}

function defect<T>(call: Call, empty: T, message: string): MutationAttempt<T> {
  return mutationBranch(call, empty, 'defect', 'VALIDATION', message);
}

function mutationBranch<T>(call: Call, empty: T, branch: string, kind: Kind, message: string): MutationAttempt<T> {
  return newMutationBranch(branch, empty, {}, failure(call, kind, message));
}

function retry<T>(call: Call, kind: Kind, message: string, delay = 0): MutationAttempt<T> {
  return newMutationRetry(failure(call, kind, message), delay);
}
