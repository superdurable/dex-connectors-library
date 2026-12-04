// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CompanyDeletion,
  type CompanyIDInput,
  type CompanyProfile,
  type ContactDeletion,
  type ContactNote,
  type ContactNoteDeletion,
  type ContactNoteIDInput,
  type ContactProfile,
  type ContactTagChange,
  type ContactTagInput,
  type EmailRecordDeletion,
  type EmailRecordIDInput,
  type FileDeletion,
  type FileIDInput,
  type GetContactInput,
  type OrderDeletion,
  type OrderIDInput,
  type OrderProfile,
  type ProductDeletion,
  type ProductIDInput,
  type ProductProfile,
  type UpdateCompanyInput,
  type UpdateContactNoteInput,
  type UpdateOrderTitleInput,
  type UpdateProductInput,
  type UpsertContactInput,
  newUpsertContactStep,
  newDeleteContactStep,
  newUpdateCompanyStep,
  newDeleteCompanyStep,
  newUpdateContactNoteStep,
  newDeleteContactNoteStep,
  newApplyContactTagStep,
  newRemoveContactTagStep,
  newUpdateOrderTitleStep,
  newDeleteOrderStep,
  newUpdateProductStep,
  newDeleteProductStep,
  newDeleteEmailRecordStep,
  newDeleteFileStep,
} from '@superdurable/connector-keap';

const ConnectionName = 'keap';


/** Create or update a contact by email using Keap duplicate matching. */
export class UpsertContactFlow implements Flow<UpsertContactInput> {
  private readonly completed = new UpsertContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapUpsertContactTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<UpsertContactInput> {
    const operation = newUpsertContactStep<UpsertContactInput>({
      stepType: 'KeapUpsertContact',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Create or update a contact by email using Keap duplicate matching." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      upserted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class UpsertContactCompleted implements Step<MutationResult<ContactProfile>> {
  getStepType(): string { return 'KeapUpsertContactCompleted'; }
  execute(context: Context, result: MutationResult<ContactProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete one Keap CRM v2 contact by ID. */
export class DeleteContactFlow implements Flow<GetContactInput> {
  private readonly completed = new DeleteContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapDeleteContactTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<GetContactInput> {
    const operation = newDeleteContactStep<GetContactInput>({
      stepType: 'KeapDeleteContact',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Delete one Keap CRM v2 contact by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class DeleteContactCompleted implements Step<MutationResult<ContactDeletion>> {
  getStepType(): string { return 'KeapDeleteContactCompleted'; }
  execute(context: Context, result: MutationResult<ContactDeletion>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace a Keap company's name by ID. */
export class UpdateCompanyFlow implements Flow<UpdateCompanyInput> {
  private readonly completed = new UpdateCompanyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapUpdateCompanyTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<UpdateCompanyInput> {
    const operation = newUpdateCompanyStep<UpdateCompanyInput>({
      stepType: 'KeapUpdateCompany',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Replace a Keap company's name by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class UpdateCompanyCompleted implements Step<MutationResult<CompanyProfile>> {
  getStepType(): string { return 'KeapUpdateCompanyCompleted'; }
  execute(context: Context, result: MutationResult<CompanyProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete one Keap company by ID. */
export class DeleteCompanyFlow implements Flow<CompanyIDInput> {
  private readonly completed = new DeleteCompanyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapDeleteCompanyTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<CompanyIDInput> {
    const operation = newDeleteCompanyStep<CompanyIDInput>({
      stepType: 'KeapDeleteCompany',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Delete one Keap company by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class DeleteCompanyCompleted implements Step<MutationResult<CompanyDeletion>> {
  getStepType(): string { return 'KeapDeleteCompanyCompleted'; }
  execute(context: Context, result: MutationResult<CompanyDeletion>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace a Keap contact note's title and text. */
export class UpdateContactNoteFlow implements Flow<UpdateContactNoteInput> {
  private readonly completed = new UpdateContactNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapUpdateContactNoteTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<UpdateContactNoteInput> {
    const operation = newUpdateContactNoteStep<UpdateContactNoteInput>({
      stepType: 'KeapUpdateContactNote',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Replace a Keap contact note's title and text." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class UpdateContactNoteCompleted implements Step<MutationResult<ContactNote>> {
  getStepType(): string { return 'KeapUpdateContactNoteCompleted'; }
  execute(context: Context, result: MutationResult<ContactNote>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete a Keap contact note. */
export class DeleteContactNoteFlow implements Flow<ContactNoteIDInput> {
  private readonly completed = new DeleteContactNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapDeleteContactNoteTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<ContactNoteIDInput> {
    const operation = newDeleteContactNoteStep<ContactNoteIDInput>({
      stepType: 'KeapDeleteContactNote',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Delete a Keap contact note." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class DeleteContactNoteCompleted implements Step<MutationResult<ContactNoteDeletion>> {
  getStepType(): string { return 'KeapDeleteContactNoteCompleted'; }
  execute(context: Context, result: MutationResult<ContactNoteDeletion>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Apply an existing Keap tag to one contact. */
export class ApplyContactTagFlow implements Flow<ContactTagInput> {
  private readonly completed = new ApplyContactTagCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapApplyContactTagTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<ContactTagInput> {
    const operation = newApplyContactTagStep<ContactTagInput>({
      stepType: 'KeapApplyContactTag',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Apply an existing Keap tag to one contact." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      applied: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class ApplyContactTagCompleted implements Step<MutationResult<ContactTagChange>> {
  getStepType(): string { return 'KeapApplyContactTagCompleted'; }
  execute(context: Context, result: MutationResult<ContactTagChange>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Remove an existing Keap tag from one contact. */
export class RemoveContactTagFlow implements Flow<ContactTagInput> {
  private readonly completed = new RemoveContactTagCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapRemoveContactTagTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<ContactTagInput> {
    const operation = newRemoveContactTagStep<ContactTagInput>({
      stepType: 'KeapRemoveContactTag',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Remove an existing Keap tag from one contact." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      removed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class RemoveContactTagCompleted implements Step<MutationResult<ContactTagChange>> {
  getStepType(): string { return 'KeapRemoveContactTagCompleted'; }
  execute(context: Context, result: MutationResult<ContactTagChange>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace a Keap order's title by ID. */
export class UpdateOrderTitleFlow implements Flow<UpdateOrderTitleInput> {
  private readonly completed = new UpdateOrderTitleCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapUpdateOrderTitleTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<UpdateOrderTitleInput> {
    const operation = newUpdateOrderTitleStep<UpdateOrderTitleInput>({
      stepType: 'KeapUpdateOrderTitle',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Replace a Keap order's title by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class UpdateOrderTitleCompleted implements Step<MutationResult<OrderProfile>> {
  getStepType(): string { return 'KeapUpdateOrderTitleCompleted'; }
  execute(context: Context, result: MutationResult<OrderProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete one Keap order by ID. */
export class DeleteOrderFlow implements Flow<OrderIDInput> {
  private readonly completed = new DeleteOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapDeleteOrderTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<OrderIDInput> {
    const operation = newDeleteOrderStep<OrderIDInput>({
      stepType: 'KeapDeleteOrder',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Delete one Keap order by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class DeleteOrderCompleted implements Step<MutationResult<OrderDeletion>> {
  getStepType(): string { return 'KeapDeleteOrderCompleted'; }
  execute(context: Context, result: MutationResult<OrderDeletion>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace a Keap product's name and price. */
export class UpdateProductFlow implements Flow<UpdateProductInput> {
  private readonly completed = new UpdateProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapUpdateProductTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<UpdateProductInput> {
    const operation = newUpdateProductStep<UpdateProductInput>({
      stepType: 'KeapUpdateProduct',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Replace a Keap product's name and price." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class UpdateProductCompleted implements Step<MutationResult<ProductProfile>> {
  getStepType(): string { return 'KeapUpdateProductCompleted'; }
  execute(context: Context, result: MutationResult<ProductProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete one Keap product by ID. */
export class DeleteProductFlow implements Flow<ProductIDInput> {
  private readonly completed = new DeleteProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapDeleteProductTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<ProductIDInput> {
    const operation = newDeleteProductStep<ProductIDInput>({
      stepType: 'KeapDeleteProduct',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Delete one Keap product by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class DeleteProductCompleted implements Step<MutationResult<ProductDeletion>> {
  getStepType(): string { return 'KeapDeleteProductCompleted'; }
  execute(context: Context, result: MutationResult<ProductDeletion>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete one Keap sent-email record. */
export class DeleteEmailRecordFlow implements Flow<EmailRecordIDInput> {
  private readonly completed = new DeleteEmailRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapDeleteEmailRecordTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<EmailRecordIDInput> {
    const operation = newDeleteEmailRecordStep<EmailRecordIDInput>({
      stepType: 'KeapDeleteEmailRecord',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Delete one Keap sent-email record." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class DeleteEmailRecordCompleted implements Step<MutationResult<EmailRecordDeletion>> {
  getStepType(): string { return 'KeapDeleteEmailRecordCompleted'; }
  execute(context: Context, result: MutationResult<EmailRecordDeletion>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete one Keap file by ID. */
export class DeleteFileFlow implements Flow<FileIDInput> {
  private readonly completed = new DeleteFileCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapDeleteFileTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<FileIDInput> {
    const operation = newDeleteFileStep<FileIDInput>({
      stepType: 'KeapDeleteFile',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Delete one Keap file by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class DeleteFileCompleted implements Step<MutationResult<FileDeletion>> {
  getStepType(): string { return 'KeapDeleteFileCompleted'; }
  execute(context: Context, result: MutationResult<FileDeletion>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
