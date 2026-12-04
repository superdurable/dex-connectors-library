// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type AppointmentMetadata,
  type CRMRecordMetadata,
  type ContactMetadata,
  type CreateAccountInput,
  type CreateAppointmentInput,
  type CreateContactInput,
  type CreateDealInput,
  type CreateNoteInput,
  type CreateSalesActivityInput,
  type NoteMetadata,
  type SalesActivityMetadata,
  newCreateContactStep,
  newCreateAccountStep,
  newCreateDealStep,
  newCreateNoteStep,
  newCreateAppointmentStep,
  newCreateSalesActivityStep,
} from '@superdurable/connector-freshworks-freshsales';

const ConnectionName = 'freshsales';


/** Create a contact with bounded duplicate sends. */
export class CreateContactFlow implements Flow<CreateContactInput> {
  private readonly completed = new CreateContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesCreateContactTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<CreateContactInput> {
    const operation = newCreateContactStep<CreateContactInput>({
      stepType: 'FreshsalesCreateContact',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Create a contact with bounded duplicate sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class CreateContactCompleted implements Step<MutationResult<ContactMetadata>> {
  getStepType(): string { return 'FreshsalesCreateContactCompleted'; }
  execute(context: Context, result: MutationResult<ContactMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a sales account with bounded duplicate sends. */
export class CreateAccountFlow implements Flow<CreateAccountInput> {
  private readonly completed = new CreateAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesCreateAccountTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<CreateAccountInput> {
    const operation = newCreateAccountStep<CreateAccountInput>({
      stepType: 'FreshsalesCreateAccount',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Create a sales account with bounded duplicate sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class CreateAccountCompleted implements Step<MutationResult<CRMRecordMetadata>> {
  getStepType(): string { return 'FreshsalesCreateAccountCompleted'; }
  execute(context: Context, result: MutationResult<CRMRecordMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a deal with amount and sales account, with bounded duplicate sends. */
export class CreateDealFlow implements Flow<CreateDealInput> {
  private readonly completed = new CreateDealCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesCreateDealTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<CreateDealInput> {
    const operation = newCreateDealStep<CreateDealInput>({
      stepType: 'FreshsalesCreateDeal',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Create a deal with amount and sales account, with bounded duplicate sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class CreateDealCompleted implements Step<MutationResult<CRMRecordMetadata>> {
  getStepType(): string { return 'FreshsalesCreateDealCompleted'; }
  execute(context: Context, result: MutationResult<CRMRecordMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a note on a contact, sales account, or deal with bounded duplicate sends. */
export class CreateNoteFlow implements Flow<CreateNoteInput> {
  private readonly completed = new CreateNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesCreateNoteTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<CreateNoteInput> {
    const operation = newCreateNoteStep<CreateNoteInput>({
      stepType: 'FreshsalesCreateNote',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Create a note on a contact, sales account, or deal with bounded duplicate sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class CreateNoteCompleted implements Step<MutationResult<NoteMetadata>> {
  getStepType(): string { return 'FreshsalesCreateNoteCompleted'; }
  execute(context: Context, result: MutationResult<NoteMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create an appointment with bounded duplicate sends. */
export class CreateAppointmentFlow implements Flow<CreateAppointmentInput> {
  private readonly completed = new CreateAppointmentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesCreateAppointmentTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<CreateAppointmentInput> {
    const operation = newCreateAppointmentStep<CreateAppointmentInput>({
      stepType: 'FreshsalesCreateAppointment',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Create an appointment with bounded duplicate sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class CreateAppointmentCompleted implements Step<MutationResult<AppointmentMetadata>> {
  getStepType(): string { return 'FreshsalesCreateAppointmentCompleted'; }
  execute(context: Context, result: MutationResult<AppointmentMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a sales activity with bounded duplicate sends. */
export class CreateSalesActivityFlow implements Flow<CreateSalesActivityInput> {
  private readonly completed = new CreateSalesActivityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesCreateSalesActivityTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<CreateSalesActivityInput> {
    const operation = newCreateSalesActivityStep<CreateSalesActivityInput>({
      stepType: 'FreshsalesCreateSalesActivity',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Create a sales activity with bounded duplicate sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class CreateSalesActivityCompleted implements Step<MutationResult<SalesActivityMetadata>> {
  getStepType(): string { return 'FreshsalesCreateSalesActivityCompleted'; }
  execute(context: Context, result: MutationResult<SalesActivityMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
