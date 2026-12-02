// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newCreateCustomVerificationEmailTemplateStep,
  newCreateEmailIdentityStep,
  newCreateEmailTemplateStep,
  newDeleteCustomVerificationEmailTemplateStep,
  newDeleteEmailIdentityStep,
  newDeleteEmailTemplateStep,
  newGetCustomVerificationEmailTemplateStep,
  newGetEmailTemplateStep,
  newListCustomVerificationEmailTemplatesStep,
  newListEmailIdentitiesStep,
  newListEmailTemplatesStep,
  newSendCustomVerificationEmailStep,
  newSendEmailStep,
  newSendTemplatedEmailStep,
  newUpdateCustomVerificationEmailTemplateStep,
  newUpdateEmailTemplateStep,
  type Connection,
  type CreateCustomVerificationEmailTemplateInput,
  type CreateEmailIdentityInput,
  type CreateEmailTemplateInput,
  type CreatedEmailIdentity,
  type CustomVerificationEmailTemplate,
  type CustomVerificationEmailTemplatePage,
  type DeleteCustomVerificationEmailTemplateInput,
  type DeleteEmailIdentityInput,
  type DeleteEmailTemplateInput,
  type DeletedEmailIdentity,
  type DeletedEmailTemplate,
  type EmailIdentityPage,
  type EmailTemplate,
  type EmailTemplatePage,
  type GetCustomVerificationEmailTemplateInput,
  type GetEmailTemplateInput,
  type ListCustomVerificationEmailTemplatesInput,
  type ListEmailIdentitiesInput,
  type ListEmailTemplatesInput,
  type SendCustomVerificationEmailInput,
  type SendEmailInput,
  type SendTemplatedEmailInput,
  type SentEmail,
  type UpdateCustomVerificationEmailTemplateInput,
  type UpdateEmailTemplateInput,
} from '@superdurable/connector-amazon-ses';

const ConnectionName = 'amazon-ses';


/** Create an email identity and return its verification state. */
export class CreateEmailIdentityFlow implements Flow<CreateEmailIdentityInput> {
  private readonly completed = new CreateEmailIdentityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESCreateEmailIdentityTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateEmailIdentityInput> {
    const operation = newCreateEmailIdentityStep<CreateEmailIdentityInput>({
      stepType: 'AmazonSESCreateEmailIdentity',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: 'Create an email identity and return its verification state.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the created result."
class CreateEmailIdentityCompleted implements Step<MutationResult<CreatedEmailIdentity>> {
  getStepType(): string { return 'AmazonSESCreateEmailIdentityCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedEmailIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of regional email identities. */
export class ListEmailIdentitiesFlow implements Flow<ListEmailIdentitiesInput> {
  private readonly completed = new ListEmailIdentitiesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESListEmailIdentitiesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListEmailIdentitiesInput> {
    const operation = newListEmailIdentitiesStep<ListEmailIdentitiesInput>({
      stepType: 'AmazonSESListEmailIdentities',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: "List one page of regional email identities." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      page: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the page result."
class ListEmailIdentitiesCompleted implements Step<QueryResult<EmailIdentityPage>> {
  getStepType(): string { return 'AmazonSESListEmailIdentitiesCompleted'; }
  execute(_context: Context, result: QueryResult<EmailIdentityPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one regional email identity. */
export class DeleteEmailIdentityFlow implements Flow<DeleteEmailIdentityInput> {
  private readonly completed = new DeleteEmailIdentityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESDeleteEmailIdentityTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteEmailIdentityInput> {
    const operation = newDeleteEmailIdentityStep<DeleteEmailIdentityInput>({
      stepType: 'AmazonSESDeleteEmailIdentity',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: "Delete one regional email identity." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the deleted result."
class DeleteEmailIdentityCompleted implements Step<MutationResult<DeletedEmailIdentity>> {
  getStepType(): string { return 'AmazonSESDeleteEmailIdentityCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedEmailIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Send one text email with bounded dispatch. */
export class SendEmailFlow implements Flow<SendEmailInput> {
  private readonly completed = new SendEmailCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESSendEmailTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendEmailInput> {
    const operation = newSendEmailStep<SendEmailInput>({
      stepType: 'AmazonSESSendEmail',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: 'Send one text email with bounded dispatch.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the sent result."
class SendEmailCompleted implements Step<MutationResult<SentEmail>> {
  getStepType(): string { return 'AmazonSESSendEmailCompleted'; }
  execute(_context: Context, result: MutationResult<SentEmail>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a named email template with bounded dispatch. */
export class CreateEmailTemplateFlow implements Flow<CreateEmailTemplateInput> {
  private readonly completed = new CreateEmailTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESCreateEmailTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateEmailTemplateInput> {
    const operation = newCreateEmailTemplateStep<CreateEmailTemplateInput>({
      stepType: 'AmazonSESCreateEmailTemplate',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: "Create a named email template with bounded dispatch." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the created result."
class CreateEmailTemplateCompleted implements Step<MutationResult<EmailTemplate>> {
  getStepType(): string { return 'AmazonSESCreateEmailTemplateCompleted'; }
  execute(_context: Context, result: MutationResult<EmailTemplate>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one named email template. */
export class GetEmailTemplateFlow implements Flow<GetEmailTemplateInput> {
  private readonly completed = new GetEmailTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESGetEmailTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetEmailTemplateInput> {
    const operation = newGetEmailTemplateStep<GetEmailTemplateInput>({
      stepType: 'AmazonSESGetEmailTemplate',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: "Read one named email template." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the found result."
class GetEmailTemplateCompleted implements Step<QueryResult<EmailTemplate>> {
  getStepType(): string { return 'AmazonSESGetEmailTemplateCompleted'; }
  execute(_context: Context, result: QueryResult<EmailTemplate>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of email template metadata. */
export class ListEmailTemplatesFlow implements Flow<ListEmailTemplatesInput> {
  private readonly completed = new ListEmailTemplatesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESListEmailTemplatesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListEmailTemplatesInput> {
    const operation = newListEmailTemplatesStep<ListEmailTemplatesInput>({
      stepType: 'AmazonSESListEmailTemplates',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: "List one page of email template metadata." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      page: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the page result."
class ListEmailTemplatesCompleted implements Step<QueryResult<EmailTemplatePage>> {
  getStepType(): string { return 'AmazonSESListEmailTemplatesCompleted'; }
  execute(_context: Context, result: QueryResult<EmailTemplatePage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the content of an email template. */
export class UpdateEmailTemplateFlow implements Flow<UpdateEmailTemplateInput> {
  private readonly completed = new UpdateEmailTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESUpdateEmailTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateEmailTemplateInput> {
    const operation = newUpdateEmailTemplateStep<UpdateEmailTemplateInput>({
      stepType: 'AmazonSESUpdateEmailTemplate',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: "Replace the content of an email template." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the updated result."
class UpdateEmailTemplateCompleted implements Step<MutationResult<EmailTemplate>> {
  getStepType(): string { return 'AmazonSESUpdateEmailTemplateCompleted'; }
  execute(_context: Context, result: MutationResult<EmailTemplate>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one named email template. */
export class DeleteEmailTemplateFlow implements Flow<DeleteEmailTemplateInput> {
  private readonly completed = new DeleteEmailTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESDeleteEmailTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteEmailTemplateInput> {
    const operation = newDeleteEmailTemplateStep<DeleteEmailTemplateInput>({
      stepType: 'AmazonSESDeleteEmailTemplate',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: 'Delete one named email template.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the deleted result."
class DeleteEmailTemplateCompleted implements Step<MutationResult<DeletedEmailTemplate>> {
  getStepType(): string { return 'AmazonSESDeleteEmailTemplateCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedEmailTemplate>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Send one templated email with bounded dispatch. */
export class SendTemplatedEmailFlow implements Flow<SendTemplatedEmailInput> {
  private readonly completed = new SendTemplatedEmailCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESSendTemplatedEmailTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendTemplatedEmailInput> {
    const operation = newSendTemplatedEmailStep<SendTemplatedEmailInput>({
      stepType: 'AmazonSESSendTemplatedEmail',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: "Send one templated email with bounded dispatch." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the sent result."
class SendTemplatedEmailCompleted implements Step<MutationResult<SentEmail>> {
  getStepType(): string { return 'AmazonSESSendTemplatedEmailCompleted'; }
  execute(_context: Context, result: MutationResult<SentEmail>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a named custom verification template. */
export class CreateCustomVerificationEmailTemplateFlow implements Flow<CreateCustomVerificationEmailTemplateInput> {
  private readonly completed = new CreateCustomVerificationEmailTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESCreateCustomVerificationEmailTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateCustomVerificationEmailTemplateInput> {
    const operation = newCreateCustomVerificationEmailTemplateStep<CreateCustomVerificationEmailTemplateInput>({
      stepType: 'AmazonSESCreateCustomVerificationEmailTemplate',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: "Create a named custom verification template." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the created result."
class CreateCustomVerificationEmailTemplateCompleted implements Step<MutationResult<CustomVerificationEmailTemplate>> {
  getStepType(): string { return 'AmazonSESCreateCustomVerificationEmailTemplateCompleted'; }
  execute(_context: Context, result: MutationResult<CustomVerificationEmailTemplate>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one named custom verification template. */
export class GetCustomVerificationEmailTemplateFlow implements Flow<GetCustomVerificationEmailTemplateInput> {
  private readonly completed = new GetCustomVerificationEmailTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESGetCustomVerificationEmailTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetCustomVerificationEmailTemplateInput> {
    const operation = newGetCustomVerificationEmailTemplateStep<GetCustomVerificationEmailTemplateInput>({
      stepType: 'AmazonSESGetCustomVerificationEmailTemplate',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: "Read one named custom verification template." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the found result."
class GetCustomVerificationEmailTemplateCompleted implements Step<QueryResult<CustomVerificationEmailTemplate>> {
  getStepType(): string { return 'AmazonSESGetCustomVerificationEmailTemplateCompleted'; }
  execute(_context: Context, result: QueryResult<CustomVerificationEmailTemplate>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of custom verification template summaries. */
export class ListCustomVerificationEmailTemplatesFlow implements Flow<ListCustomVerificationEmailTemplatesInput> {
  private readonly completed = new ListCustomVerificationEmailTemplatesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESListCustomVerificationEmailTemplatesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCustomVerificationEmailTemplatesInput> {
    const operation = newListCustomVerificationEmailTemplatesStep<ListCustomVerificationEmailTemplatesInput>({
      stepType: 'AmazonSESListCustomVerificationEmailTemplates',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: "List one page of custom verification template summaries." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      page: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the page result."
class ListCustomVerificationEmailTemplatesCompleted implements Step<QueryResult<CustomVerificationEmailTemplatePage>> {
  getStepType(): string { return 'AmazonSESListCustomVerificationEmailTemplatesCompleted'; }
  execute(_context: Context, result: QueryResult<CustomVerificationEmailTemplatePage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a named custom verification template. */
export class UpdateCustomVerificationEmailTemplateFlow implements Flow<UpdateCustomVerificationEmailTemplateInput> {
  private readonly completed = new UpdateCustomVerificationEmailTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESUpdateCustomVerificationEmailTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateCustomVerificationEmailTemplateInput> {
    const operation = newUpdateCustomVerificationEmailTemplateStep<UpdateCustomVerificationEmailTemplateInput>({
      stepType: 'AmazonSESUpdateCustomVerificationEmailTemplate',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: "Replace a named custom verification template." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the updated result."
class UpdateCustomVerificationEmailTemplateCompleted implements Step<MutationResult<CustomVerificationEmailTemplate>> {
  getStepType(): string { return 'AmazonSESUpdateCustomVerificationEmailTemplateCompleted'; }
  execute(_context: Context, result: MutationResult<CustomVerificationEmailTemplate>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one named custom verification template. */
export class DeleteCustomVerificationEmailTemplateFlow implements Flow<DeleteCustomVerificationEmailTemplateInput> {
  private readonly completed = new DeleteCustomVerificationEmailTemplateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESDeleteCustomVerificationEmailTemplateTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteCustomVerificationEmailTemplateInput> {
    const operation = newDeleteCustomVerificationEmailTemplateStep<DeleteCustomVerificationEmailTemplateInput>({
      stepType: 'AmazonSESDeleteCustomVerificationEmailTemplate',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: 'Delete one named custom verification template.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the deleted result."
class DeleteCustomVerificationEmailTemplateCompleted implements Step<MutationResult<DeletedEmailTemplate>> {
  getStepType(): string { return 'AmazonSESDeleteCustomVerificationEmailTemplateCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedEmailTemplate>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Send a custom verification email with bounded dispatch. */
export class SendCustomVerificationEmailFlow implements Flow<SendCustomVerificationEmailInput> {
  private readonly completed = new SendCustomVerificationEmailCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AmazonSESSendCustomVerificationEmailTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendCustomVerificationEmailInput> {
    const operation = newSendCustomVerificationEmailStep<SendCustomVerificationEmailInput>({
      stepType: 'AmazonSESSendCustomVerificationEmail',
      annotations: { groupId: 'amazon-ses', groupLabel: 'Amazon SES',
        explanation: "Send a custom verification email with bounded dispatch." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:amazon-ses group-label:"Amazon SES"
// dex:explanation text:"Return the sent result."
class SendCustomVerificationEmailCompleted implements Step<MutationResult<SentEmail>> {
  getStepType(): string { return 'AmazonSESSendCustomVerificationEmailCompleted'; }
  execute(_context: Context, result: MutationResult<SentEmail>): StepDecision {
    return gracefulComplete(result.value);
  }
}
