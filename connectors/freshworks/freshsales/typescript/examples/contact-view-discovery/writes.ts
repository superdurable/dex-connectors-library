// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type AppointmentMetadata,
  type CRMRecordMetadata,
  type ContactMetadata,
  type DeleteAccountInput,
  type DeleteAppointmentInput,
  type DeleteContactInput,
  type DeleteDealInput,
  type DeleteNoteInput,
  type DeleteSalesActivityInput,
  type DeletedCRMRecord,
  type DeletedContact,
  type NoteMetadata,
  type SalesActivityMetadata,
  type UpdateAccountInput,
  type UpdateAppointmentInput,
  type UpdateContactInput,
  type UpdateDealInput,
  type UpdateNoteInput,
  type UpdateSalesActivityInput,
  newUpdateContactStep,
  newDeleteContactStep,
  newUpdateAccountStep,
  newDeleteAccountStep,
  newUpdateDealStep,
  newDeleteDealStep,
  newUpdateNoteStep,
  newDeleteNoteStep,
  newUpdateAppointmentStep,
  newDeleteAppointmentStep,
  newUpdateSalesActivityStep,
  newDeleteSalesActivityStep,
} from '@superdurable/connector-freshworks-freshsales';

const ConnectionName = 'freshsales';


/** Replace one contact's first and last names. */
export class UpdateContactFlow implements Flow<UpdateContactInput> {
  private readonly completed = new UpdateContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesUpdateContactTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<UpdateContactInput> {
    const operation = newUpdateContactStep<UpdateContactInput>({
      stepType: 'FreshsalesUpdateContact',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Replace one contact's first and last names." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class UpdateContactCompleted implements Step<MutationResult<ContactMetadata>> {
  getStepType(): string { return 'FreshsalesUpdateContactCompleted'; }
  execute(context: Context, result: MutationResult<ContactMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete a contact by ID; a missing contact is already deleted. */
export class DeleteContactFlow implements Flow<DeleteContactInput> {
  private readonly completed = new DeleteContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesDeleteContactTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<DeleteContactInput> {
    const operation = newDeleteContactStep<DeleteContactInput>({
      stepType: 'FreshsalesDeleteContact',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Delete a contact by ID; a missing contact is already deleted." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class DeleteContactCompleted implements Step<MutationResult<DeletedContact>> {
  getStepType(): string { return 'FreshsalesDeleteContactCompleted'; }
  execute(context: Context, result: MutationResult<DeletedContact>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace one sales account name. */
export class UpdateAccountFlow implements Flow<UpdateAccountInput> {
  private readonly completed = new UpdateAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesUpdateAccountTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<UpdateAccountInput> {
    const operation = newUpdateAccountStep<UpdateAccountInput>({
      stepType: 'FreshsalesUpdateAccount',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Replace one sales account name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class UpdateAccountCompleted implements Step<MutationResult<CRMRecordMetadata>> {
  getStepType(): string { return 'FreshsalesUpdateAccountCompleted'; }
  execute(context: Context, result: MutationResult<CRMRecordMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete one sales account without deleting associated contacts or deals. */
export class DeleteAccountFlow implements Flow<DeleteAccountInput> {
  private readonly completed = new DeleteAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesDeleteAccountTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<DeleteAccountInput> {
    const operation = newDeleteAccountStep<DeleteAccountInput>({
      stepType: 'FreshsalesDeleteAccount',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Delete one sales account without deleting associated contacts or deals." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class DeleteAccountCompleted implements Step<MutationResult<DeletedCRMRecord>> {
  getStepType(): string { return 'FreshsalesDeleteAccountCompleted'; }
  execute(context: Context, result: MutationResult<DeletedCRMRecord>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace one deal name. */
export class UpdateDealFlow implements Flow<UpdateDealInput> {
  private readonly completed = new UpdateDealCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesUpdateDealTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<UpdateDealInput> {
    const operation = newUpdateDealStep<UpdateDealInput>({
      stepType: 'FreshsalesUpdateDeal',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Replace one deal name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class UpdateDealCompleted implements Step<MutationResult<CRMRecordMetadata>> {
  getStepType(): string { return 'FreshsalesUpdateDealCompleted'; }
  execute(context: Context, result: MutationResult<CRMRecordMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete one deal by ID. */
export class DeleteDealFlow implements Flow<DeleteDealInput> {
  private readonly completed = new DeleteDealCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesDeleteDealTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<DeleteDealInput> {
    const operation = newDeleteDealStep<DeleteDealInput>({
      stepType: 'FreshsalesDeleteDeal',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Delete one deal by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class DeleteDealCompleted implements Step<MutationResult<DeletedCRMRecord>> {
  getStepType(): string { return 'FreshsalesDeleteDealCompleted'; }
  execute(context: Context, result: MutationResult<DeletedCRMRecord>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace the text of an existing note. */
export class UpdateNoteFlow implements Flow<UpdateNoteInput> {
  private readonly completed = new UpdateNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesUpdateNoteTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<UpdateNoteInput> {
    const operation = newUpdateNoteStep<UpdateNoteInput>({
      stepType: 'FreshsalesUpdateNote',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Replace the text of an existing note." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class UpdateNoteCompleted implements Step<MutationResult<NoteMetadata>> {
  getStepType(): string { return 'FreshsalesUpdateNoteCompleted'; }
  execute(context: Context, result: MutationResult<NoteMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete one note by ID. */
export class DeleteNoteFlow implements Flow<DeleteNoteInput> {
  private readonly completed = new DeleteNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesDeleteNoteTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<DeleteNoteInput> {
    const operation = newDeleteNoteStep<DeleteNoteInput>({
      stepType: 'FreshsalesDeleteNote',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Delete one note by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class DeleteNoteCompleted implements Step<MutationResult<DeletedCRMRecord>> {
  getStepType(): string { return 'FreshsalesDeleteNoteCompleted'; }
  execute(context: Context, result: MutationResult<DeletedCRMRecord>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace an appointment title. */
export class UpdateAppointmentFlow implements Flow<UpdateAppointmentInput> {
  private readonly completed = new UpdateAppointmentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesUpdateAppointmentTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<UpdateAppointmentInput> {
    const operation = newUpdateAppointmentStep<UpdateAppointmentInput>({
      stepType: 'FreshsalesUpdateAppointment',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Replace an appointment title." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class UpdateAppointmentCompleted implements Step<MutationResult<AppointmentMetadata>> {
  getStepType(): string { return 'FreshsalesUpdateAppointmentCompleted'; }
  execute(context: Context, result: MutationResult<AppointmentMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete an appointment by ID. */
export class DeleteAppointmentFlow implements Flow<DeleteAppointmentInput> {
  private readonly completed = new DeleteAppointmentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesDeleteAppointmentTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<DeleteAppointmentInput> {
    const operation = newDeleteAppointmentStep<DeleteAppointmentInput>({
      stepType: 'FreshsalesDeleteAppointment',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Delete an appointment by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class DeleteAppointmentCompleted implements Step<MutationResult<DeletedCRMRecord>> {
  getStepType(): string { return 'FreshsalesDeleteAppointmentCompleted'; }
  execute(context: Context, result: MutationResult<DeletedCRMRecord>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace a sales activity title. */
export class UpdateSalesActivityFlow implements Flow<UpdateSalesActivityInput> {
  private readonly completed = new UpdateSalesActivityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesUpdateSalesActivityTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<UpdateSalesActivityInput> {
    const operation = newUpdateSalesActivityStep<UpdateSalesActivityInput>({
      stepType: 'FreshsalesUpdateSalesActivity',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Replace a sales activity title." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class UpdateSalesActivityCompleted implements Step<MutationResult<SalesActivityMetadata>> {
  getStepType(): string { return 'FreshsalesUpdateSalesActivityCompleted'; }
  execute(context: Context, result: MutationResult<SalesActivityMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete a sales activity by ID. */
export class DeleteSalesActivityFlow implements Flow<DeleteSalesActivityInput> {
  private readonly completed = new DeleteSalesActivityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesDeleteSalesActivityTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<DeleteSalesActivityInput> {
    const operation = newDeleteSalesActivityStep<DeleteSalesActivityInput>({
      stepType: 'FreshsalesDeleteSalesActivity',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Delete a sales activity by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class DeleteSalesActivityCompleted implements Step<MutationResult<DeletedCRMRecord>> {
  getStepType(): string { return 'FreshsalesDeleteSalesActivityCompleted'; }
  execute(context: Context, result: MutationResult<DeletedCRMRecord>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
