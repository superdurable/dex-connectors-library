// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newActivateBounceStep,
  newBypassInboundMessageStep,
  newCreateSuppressionStep,
  newCreateTemplateStep,
  newDeleteSuppressionStep,
  newDeleteTemplateStep,
  newGetBounceStep,
  newGetInboundMessageDetailsStep,
  newGetTemplateStep,
  newListBouncesStep,
  newListInboundMessagesStep,
  newListSuppressionsStep,
  newListTemplatesStep,
  newRetryInboundMessageStep,
  newSendEmailStep,
  newSendEmailWithTemplateStep,
  newUpdateTemplateStep,
  type ActivateBounceInput,
  type Bounce,
  type BouncePage,
  type Connection,
  type CreateSuppressionInput,
  type CreateTemplateInput,
  type DeleteSuppressionInput,
  type DeleteTemplateInput,
  type DeletedTemplate,
  type GetBounceInput,
  type GetInboundMessageDetailsInput,
  type GetTemplateInput,
  type InboundMessage,
  type InboundMessageAction,
  type InboundMessageActionInput,
  type InboundMessagePage,
  type ListBouncesInput,
  type ListInboundMessagesInput,
  type ListSuppressionsInput,
  type ListTemplatesInput,
  type SendEmailInput,
  type SendEmailWithTemplateInput,
  type SentEmail,
  type SuppressionAction,
  type SuppressionPage,
  type Template,
  type TemplatePage,
  type UpdateTemplateInput,
} from '@superdurable/connector-postmark';

const ConnectionName = 'postmark';


/** Send one transactional email with a durable dispatch fence and call-specific read-back marker. */
export class SendEmailFlow implements Flow<SendEmailInput> {
  private readonly completed = new SendEmailCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkSendEmailTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendEmailInput> {
    const operation = newSendEmailStep<SendEmailInput>({
      stepType: 'PostmarkSendEmail',
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "Send one transactional email with a durable dispatch fence and call-specific read-back marker." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the sent result."
class SendEmailCompleted implements Step<MutationResult<SentEmail>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentEmail>>();
  getStepType(): string { return 'PostmarkSendEmailCompleted'; }
  execute(_context: Context, result: MutationResult<SentEmail>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** ListTemplates through the Postmark server-token Templates API. */
export class ListTemplatesFlow implements Flow<ListTemplatesInput> {
  private readonly completed = new ListTemplatesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkListTemplatesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTemplatesInput> {
    const operation = newListTemplatesStep<ListTemplatesInput>({
      stepType: 'PostmarkListTemplates',
      inputCodec: exactIntegerJSONCodec<ListTemplatesInput>(),
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "ListTemplates through the Postmark server-token Templates API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the listed result."
class ListTemplatesCompleted implements Step<QueryResult<TemplatePage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<TemplatePage>>();
  getStepType(): string { return 'PostmarkListTemplatesCompleted'; }
  execute(_context: Context, result: QueryResult<TemplatePage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** GetTemplate through the Postmark server-token Templates API. */
export class GetTemplateFlow implements Flow<GetTemplateInput> {
  private readonly completed = new GetTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkGetTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetTemplateInput> {
    const operation = newGetTemplateStep<GetTemplateInput>({
      stepType: 'PostmarkGetTemplate',
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "GetTemplate through the Postmark server-token Templates API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the found result."
class GetTemplateCompleted implements Step<QueryResult<Template>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Template>>();
  getStepType(): string { return 'PostmarkGetTemplateCompleted'; }
  execute(_context: Context, result: QueryResult<Template>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** CreateTemplate through the Postmark server-token Templates API. */
export class CreateTemplateFlow implements Flow<CreateTemplateInput> {
  private readonly completed = new CreateTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkCreateTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateTemplateInput> {
    const operation = newCreateTemplateStep<CreateTemplateInput>({
      stepType: 'PostmarkCreateTemplate',
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "CreateTemplate through the Postmark server-token Templates API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the created result."
class CreateTemplateCompleted implements Step<MutationResult<Template>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Template>>();
  getStepType(): string { return 'PostmarkCreateTemplateCompleted'; }
  execute(_context: Context, result: MutationResult<Template>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** UpdateTemplate through the Postmark server-token Templates API. */
export class UpdateTemplateFlow implements Flow<UpdateTemplateInput> {
  private readonly completed = new UpdateTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkUpdateTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateTemplateInput> {
    const operation = newUpdateTemplateStep<UpdateTemplateInput>({
      stepType: 'PostmarkUpdateTemplate',
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "UpdateTemplate through the Postmark server-token Templates API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the updated result."
class UpdateTemplateCompleted implements Step<MutationResult<Template>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Template>>();
  getStepType(): string { return 'PostmarkUpdateTemplateCompleted'; }
  execute(_context: Context, result: MutationResult<Template>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** DeleteTemplate through the Postmark server-token Templates API. */
export class DeleteTemplateFlow implements Flow<DeleteTemplateInput> {
  private readonly completed = new DeleteTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkDeleteTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteTemplateInput> {
    const operation = newDeleteTemplateStep<DeleteTemplateInput>({
      stepType: 'PostmarkDeleteTemplate',
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "DeleteTemplate through the Postmark server-token Templates API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the deleted result."
class DeleteTemplateCompleted implements Step<MutationResult<DeletedTemplate>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedTemplate>>();
  getStepType(): string { return 'PostmarkDeleteTemplateCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedTemplate>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** ListBounces through the Postmark server-token Bounce API. */
export class ListBouncesFlow implements Flow<ListBouncesInput> {
  private readonly completed = new ListBouncesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkListBouncesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListBouncesInput> {
    const operation = newListBouncesStep<ListBouncesInput>({
      stepType: 'PostmarkListBounces',
      inputCodec: exactIntegerJSONCodec<ListBouncesInput>(),
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "ListBounces through the Postmark server-token Bounce API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the listed result."
class ListBouncesCompleted implements Step<QueryResult<BouncePage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<BouncePage>>();
  getStepType(): string { return 'PostmarkListBouncesCompleted'; }
  execute(_context: Context, result: QueryResult<BouncePage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** GetBounce through the Postmark server-token Bounce API. */
export class GetBounceFlow implements Flow<GetBounceInput> {
  private readonly completed = new GetBounceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkGetBounceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetBounceInput> {
    const operation = newGetBounceStep<GetBounceInput>({
      stepType: 'PostmarkGetBounce',
      inputCodec: exactIntegerJSONCodec<GetBounceInput>(),
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "GetBounce through the Postmark server-token Bounce API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the found result."
class GetBounceCompleted implements Step<QueryResult<Bounce>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Bounce>>();
  getStepType(): string { return 'PostmarkGetBounceCompleted'; }
  execute(_context: Context, result: QueryResult<Bounce>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** ActivateBounce through the Postmark server-token Bounce API. */
export class ActivateBounceFlow implements Flow<ActivateBounceInput> {
  private readonly completed = new ActivateBounceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkActivateBounceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ActivateBounceInput> {
    const operation = newActivateBounceStep<ActivateBounceInput>({
      stepType: 'PostmarkActivateBounce',
      inputCodec: exactIntegerJSONCodec<ActivateBounceInput>(),
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "ActivateBounce through the Postmark server-token Bounce API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      activated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the activated result."
class ActivateBounceCompleted implements Step<MutationResult<Bounce>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Bounce>>();
  getStepType(): string { return 'PostmarkActivateBounceCompleted'; }
  execute(_context: Context, result: MutationResult<Bounce>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** ListSuppressions through the Postmark server-token Suppressions API. */
export class ListSuppressionsFlow implements Flow<ListSuppressionsInput> {
  private readonly completed = new ListSuppressionsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkListSuppressionsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSuppressionsInput> {
    const operation = newListSuppressionsStep<ListSuppressionsInput>({
      stepType: 'PostmarkListSuppressions',
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "ListSuppressions through the Postmark server-token Suppressions API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the listed result."
class ListSuppressionsCompleted implements Step<QueryResult<SuppressionPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SuppressionPage>>();
  getStepType(): string { return 'PostmarkListSuppressionsCompleted'; }
  execute(_context: Context, result: QueryResult<SuppressionPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** CreateSuppression through the Postmark server-token Suppressions API. */
export class CreateSuppressionFlow implements Flow<CreateSuppressionInput> {
  private readonly completed = new CreateSuppressionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkCreateSuppressionTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateSuppressionInput> {
    const operation = newCreateSuppressionStep<CreateSuppressionInput>({
      stepType: 'PostmarkCreateSuppression',
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "CreateSuppression through the Postmark server-token Suppressions API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      suppressed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the suppressed result."
class CreateSuppressionCompleted implements Step<MutationResult<SuppressionAction>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SuppressionAction>>();
  getStepType(): string { return 'PostmarkCreateSuppressionCompleted'; }
  execute(_context: Context, result: MutationResult<SuppressionAction>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** DeleteSuppression through the Postmark server-token Suppressions API. */
export class DeleteSuppressionFlow implements Flow<DeleteSuppressionInput> {
  private readonly completed = new DeleteSuppressionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkDeleteSuppressionTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteSuppressionInput> {
    const operation = newDeleteSuppressionStep<DeleteSuppressionInput>({
      stepType: 'PostmarkDeleteSuppression',
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "DeleteSuppression through the Postmark server-token Suppressions API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the deleted result."
class DeleteSuppressionCompleted implements Step<MutationResult<SuppressionAction>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SuppressionAction>>();
  getStepType(): string { return 'PostmarkDeleteSuppressionCompleted'; }
  execute(_context: Context, result: MutationResult<SuppressionAction>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Send one transactional email using a Postmark template alias and model. */
export class SendEmailWithTemplateFlow implements Flow<SendEmailWithTemplateInput> {
  private readonly completed = new SendEmailWithTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkSendEmailWithTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendEmailWithTemplateInput> {
    const operation = newSendEmailWithTemplateStep<SendEmailWithTemplateInput>({
      stepType: 'PostmarkSendEmailWithTemplate',
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "Send one transactional email using a Postmark template alias and model." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the sent result."
class SendEmailWithTemplateCompleted implements Step<MutationResult<SentEmail>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentEmail>>();
  getStepType(): string { return 'PostmarkSendEmailWithTemplateCompleted'; }
  execute(_context: Context, result: MutationResult<SentEmail>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** ListInboundMessages through the Postmark server-token Messages API. */
export class ListInboundMessagesFlow implements Flow<ListInboundMessagesInput> {
  private readonly completed = new ListInboundMessagesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkListInboundMessagesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListInboundMessagesInput> {
    const operation = newListInboundMessagesStep<ListInboundMessagesInput>({
      stepType: 'PostmarkListInboundMessages',
      inputCodec: exactIntegerJSONCodec<ListInboundMessagesInput>(),
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "ListInboundMessages through the Postmark server-token Messages API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the listed result."
class ListInboundMessagesCompleted implements Step<QueryResult<InboundMessagePage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InboundMessagePage>>();
  getStepType(): string { return 'PostmarkListInboundMessagesCompleted'; }
  execute(_context: Context, result: QueryResult<InboundMessagePage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** GetInboundMessageDetails through the Postmark server-token Messages API. */
export class GetInboundMessageDetailsFlow implements Flow<GetInboundMessageDetailsInput> {
  private readonly completed = new GetInboundMessageDetailsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkGetInboundMessageDetailsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetInboundMessageDetailsInput> {
    const operation = newGetInboundMessageDetailsStep<GetInboundMessageDetailsInput>({
      stepType: 'PostmarkGetInboundMessageDetails',
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "GetInboundMessageDetails through the Postmark server-token Messages API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the found result."
class GetInboundMessageDetailsCompleted implements Step<QueryResult<InboundMessage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InboundMessage>>();
  getStepType(): string { return 'PostmarkGetInboundMessageDetailsCompleted'; }
  execute(_context: Context, result: QueryResult<InboundMessage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** BypassInboundMessage through the Postmark server-token Messages API. */
export class BypassInboundMessageFlow implements Flow<InboundMessageActionInput> {
  private readonly completed = new BypassInboundMessageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkBypassInboundMessageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<InboundMessageActionInput> {
    const operation = newBypassInboundMessageStep<InboundMessageActionInput>({
      stepType: 'PostmarkBypassInboundMessage',
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "BypassInboundMessage through the Postmark server-token Messages API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      bypassed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the bypassed result."
class BypassInboundMessageCompleted implements Step<MutationResult<InboundMessageAction>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InboundMessageAction>>();
  getStepType(): string { return 'PostmarkBypassInboundMessageCompleted'; }
  execute(_context: Context, result: MutationResult<InboundMessageAction>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** RetryInboundMessage through the Postmark server-token Messages API. */
export class RetryInboundMessageFlow implements Flow<InboundMessageActionInput> {
  private readonly completed = new RetryInboundMessageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PostmarkRetryInboundMessageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<InboundMessageActionInput> {
    const operation = newRetryInboundMessageStep<InboundMessageActionInput>({
      stepType: 'PostmarkRetryInboundMessage',
      annotations: { groupId: 'postmark', groupLabel: 'Postmark',
        explanation: "RetryInboundMessage through the Postmark server-token Messages API." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      retried: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:postmark group-label:"Postmark"
// dex:explanation text:"Return the retried result."
class RetryInboundMessageCompleted implements Step<MutationResult<InboundMessageAction>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InboundMessageAction>>();
  getStepType(): string { return 'PostmarkRetryInboundMessageCompleted'; }
  execute(_context: Context, result: MutationResult<InboundMessageAction>): StepDecision {
    return gracefulComplete(result.value);
  }
}
