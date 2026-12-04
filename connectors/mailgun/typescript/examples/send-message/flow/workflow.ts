// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute,
  StepList,
  StepRef,
  forceFail,
  goTo,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import { newSendMessageStep, type Connection, type SentMessage } from '@superdurable/connector-mailgun';

/** Plain-text email collected by the example start form. */
export interface EmailRequest {
  domain: string;
  sender: string;
  recipient: string;
  subject: string;
  text: string;
}

/** Static Dex Web connection name for the Mailgun example. */
export const ConnectionName = 'mailgun';
/** Safe result retained in Flow persistence. */
export const sentMessage = new Attribute<SentMessage>('mailgun-sent-message', jsonCodec<SentMessage>());

/** Queue one email through a verified Mailgun domain. */
export class SendMessageFlow implements Flow<EmailRequest> {
  private readonly start = new StartSendMessage();
  private readonly complete = new CompleteSendMessage();
  /** Bind the static Mailgun connection during registration. */
  constructor(private readonly connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('Mailgun example requires its static connection');
  }
  /** Stable application Flow identity. */ getFlowType(): string {
    return 'MailgunSendMessageTypeScript';
  }
  /** Register the start, provider, and completion Steps. */
  getSteps(): StepList<EmailRequest> {
    return StepList.startStep(this.start).otherSteps(
      newSendMessageStep({
        stepType: 'CallMailgunSendMessage',
        annotations: {
          groupId: 'mailgun-message',
          groupLabel: 'Mailgun Messages',
          explanation: 'Queue the validated email and record the provider message ID.',
        },
        connection: this.connection,
        connectionName: ConnectionName,
        mapToOperationInput: (input: EmailRequest) => ({
          domainName: input.domain,
          from: input.sender,
          to: [input.recipient],
          subject: input.subject,
          text: input.text,
        }),
        sent: this.complete,
      }),
      this.complete,
    );
  }
  /** Register the result Attribute. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [sentMessage] };
  }
}

/** Pass valid application input into the provider Step. */
// dex:group group-id:mailgun-message group-label:"Mailgun Messages"
// dex:explanation text:"Validate the requested domain and pass it to the Mailgun operation."
class StartSendMessage implements Step<EmailRequest> {
  getStepType(): string {
    return 'StartMailgunSendMessage';
  }
  execute(_context: Context, input: EmailRequest): StepDecision {
    if (!input.domain) return forceFail('Mailgun domain is required');
    return goTo(new StepRef('CallMailgunSendMessage'), input);
  }
}

/** Persist and return the confirmed message ID. */
// dex:group group-id:mailgun-message group-label:"Mailgun Messages"
// dex:explanation text:"Store the confirmed message ID and complete the Flow."
class CompleteSendMessage implements Step<MutationResult<SentMessage>> {
  getStepType(): string {
    return 'CompleteMailgunSendMessage';
  }
  execute(context: Context, result: MutationResult<SentMessage>): StepDecision {
    sentMessage.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
