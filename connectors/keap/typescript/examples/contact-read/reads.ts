// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CompaniesPage,
  type CompanyIDInput,
  type CompanyProfile,
  type ContactNote,
  type ContactNoteIDInput,
  type ContactNotesPage,
  type ContactTagsPage,
  type ContactsPage,
  type EmailsPage,
  type FilesPage,
  type ListCompaniesInput,
  type ListContactNotesInput,
  type ListContactTagsInput,
  type ListContactsInput,
  type ListEmailsInput,
  type ListFilesInput,
  type ListOrdersInput,
  type ListProductsInput,
  type OrderIDInput,
  type OrderProfile,
  type OrdersPage,
  type ProductIDInput,
  type ProductProfile,
  type ProductsPage,
  newListContactsStep,
  newGetCompanyStep,
  newListCompaniesStep,
  newGetContactNoteStep,
  newListContactNotesStep,
  newListContactTagsStep,
  newGetOrderStep,
  newListOrdersStep,
  newGetProductStep,
  newListProductsStep,
  newListEmailsStep,
  newListFilesStep,
} from '@superdurable/connector-keap';

const ConnectionName = 'keap';


/** List one bounded page of Keap CRM v2 contacts. */
export class ListContactsFlow implements Flow<ListContactsInput> {
  private readonly completed = new ListContactsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapListContactsTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<ListContactsInput> {
    const operation = newListContactsStep<ListContactsInput>({
      stepType: 'KeapListContacts',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "List one bounded page of Keap CRM v2 contacts." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class ListContactsCompleted implements Step<QueryResult<ContactsPage>> {
  getStepType(): string { return 'KeapListContactsCompleted'; }
  execute(context: Context, result: QueryResult<ContactsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one Keap company by ID. */
export class GetCompanyFlow implements Flow<CompanyIDInput> {
  private readonly completed = new GetCompanyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapGetCompanyTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<CompanyIDInput> {
    const operation = newGetCompanyStep<CompanyIDInput>({
      stepType: 'KeapGetCompany',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Read one Keap company by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class GetCompanyCompleted implements Step<QueryResult<CompanyProfile>> {
  getStepType(): string { return 'KeapGetCompanyCompleted'; }
  execute(context: Context, result: QueryResult<CompanyProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of Keap companies. */
export class ListCompaniesFlow implements Flow<ListCompaniesInput> {
  private readonly completed = new ListCompaniesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapListCompaniesTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<ListCompaniesInput> {
    const operation = newListCompaniesStep<ListCompaniesInput>({
      stepType: 'KeapListCompanies',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "List one bounded page of Keap companies." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class ListCompaniesCompleted implements Step<QueryResult<CompaniesPage>> {
  getStepType(): string { return 'KeapListCompaniesCompleted'; }
  execute(context: Context, result: QueryResult<CompaniesPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one note attached to a Keap contact. */
export class GetContactNoteFlow implements Flow<ContactNoteIDInput> {
  private readonly completed = new GetContactNoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapGetContactNoteTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<ContactNoteIDInput> {
    const operation = newGetContactNoteStep<ContactNoteIDInput>({
      stepType: 'KeapGetContactNote',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Read one note attached to a Keap contact." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class GetContactNoteCompleted implements Step<QueryResult<ContactNote>> {
  getStepType(): string { return 'KeapGetContactNoteCompleted'; }
  execute(context: Context, result: QueryResult<ContactNote>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one page of notes attached to a Keap contact. */
export class ListContactNotesFlow implements Flow<ListContactNotesInput> {
  private readonly completed = new ListContactNotesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapListContactNotesTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<ListContactNotesInput> {
    const operation = newListContactNotesStep<ListContactNotesInput>({
      stepType: 'KeapListContactNotes',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "List one page of notes attached to a Keap contact." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class ListContactNotesCompleted implements Step<QueryResult<ContactNotesPage>> {
  getStepType(): string { return 'KeapListContactNotesCompleted'; }
  execute(context: Context, result: QueryResult<ContactNotesPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one page of tags applied to a Keap contact. */
export class ListContactTagsFlow implements Flow<ListContactTagsInput> {
  private readonly completed = new ListContactTagsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapListContactTagsTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<ListContactTagsInput> {
    const operation = newListContactTagsStep<ListContactTagsInput>({
      stepType: 'KeapListContactTags',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "List one page of tags applied to a Keap contact." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class ListContactTagsCompleted implements Step<QueryResult<ContactTagsPage>> {
  getStepType(): string { return 'KeapListContactTagsCompleted'; }
  execute(context: Context, result: QueryResult<ContactTagsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one Keap order by ID. */
export class GetOrderFlow implements Flow<OrderIDInput> {
  private readonly completed = new GetOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapGetOrderTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<OrderIDInput> {
    const operation = newGetOrderStep<OrderIDInput>({
      stepType: 'KeapGetOrder',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Read one Keap order by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class GetOrderCompleted implements Step<QueryResult<OrderProfile>> {
  getStepType(): string { return 'KeapGetOrderCompleted'; }
  execute(context: Context, result: QueryResult<OrderProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of Keap orders. */
export class ListOrdersFlow implements Flow<ListOrdersInput> {
  private readonly completed = new ListOrdersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapListOrdersTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<ListOrdersInput> {
    const operation = newListOrdersStep<ListOrdersInput>({
      stepType: 'KeapListOrders',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "List one bounded page of Keap orders." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class ListOrdersCompleted implements Step<QueryResult<OrdersPage>> {
  getStepType(): string { return 'KeapListOrdersCompleted'; }
  execute(context: Context, result: QueryResult<OrdersPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one Keap product by ID. */
export class GetProductFlow implements Flow<ProductIDInput> {
  private readonly completed = new GetProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapGetProductTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<ProductIDInput> {
    const operation = newGetProductStep<ProductIDInput>({
      stepType: 'KeapGetProduct',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "Read one Keap product by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class GetProductCompleted implements Step<QueryResult<ProductProfile>> {
  getStepType(): string { return 'KeapGetProductCompleted'; }
  execute(context: Context, result: QueryResult<ProductProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of Keap products. */
export class ListProductsFlow implements Flow<ListProductsInput> {
  private readonly completed = new ListProductsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapListProductsTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<ListProductsInput> {
    const operation = newListProductsStep<ListProductsInput>({
      stepType: 'KeapListProducts',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "List one bounded page of Keap products." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class ListProductsCompleted implements Step<QueryResult<ProductsPage>> {
  getStepType(): string { return 'KeapListProductsCompleted'; }
  execute(context: Context, result: QueryResult<ProductsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of Keap sent-email records. */
export class ListEmailsFlow implements Flow<ListEmailsInput> {
  private readonly completed = new ListEmailsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapListEmailsTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<ListEmailsInput> {
    const operation = newListEmailsStep<ListEmailsInput>({
      stepType: 'KeapListEmails',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "List one bounded page of Keap sent-email records." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class ListEmailsCompleted implements Step<QueryResult<EmailsPage>> {
  getStepType(): string { return 'KeapListEmailsCompleted'; }
  execute(context: Context, result: QueryResult<EmailsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of Keap file metadata. */
export class ListFilesFlow implements Flow<ListFilesInput> {
  private readonly completed = new ListFilesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'KeapListFilesTypeScript'; }
  /** Register the Keap operation and completion Steps. */
  getSteps(): StepList<ListFilesInput> {
    const operation = newListFilesStep<ListFilesInput>({
      stepType: 'KeapListFiles',
      annotations: { groupId: 'keap', groupLabel: 'Keap', explanation: "List one bounded page of Keap file metadata." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:keap group-label:"Keap"
// dex:explanation text:"Return the successful result."
class ListFilesCompleted implements Step<QueryResult<FilesPage>> {
  getStepType(): string { return 'KeapListFilesCompleted'; }
  execute(context: Context, result: QueryResult<FilesPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
