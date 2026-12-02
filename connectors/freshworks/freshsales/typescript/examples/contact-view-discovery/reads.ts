// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type AppointmentMetadata,
  type AppointmentPage,
  type CRMRecordMetadata,
  type CRMRecordsPage,
  type CRMViews,
  type ContactsPage,
  type GetAccountInput,
  type GetAppointmentInput,
  type GetDealInput,
  type GetSalesActivityInput,
  type ListAccountViewsInput,
  type ListAccountsInput,
  type ListAppointmentsInput,
  type ListContactsInput,
  type ListDealViewsInput,
  type ListDealsInput,
  type ListSalesActivitiesInput,
  type SalesActivityMetadata,
  type SalesActivityPage,
  newListContactsStep,
  newListAccountViewsStep,
  newGetAccountStep,
  newListAccountsStep,
  newListDealViewsStep,
  newGetDealStep,
  newListDealsStep,
  newGetAppointmentStep,
  newListAppointmentsStep,
  newGetSalesActivityStep,
  newListSalesActivitiesStep,
} from '@superdurable/connector-freshworks-freshsales';

const ConnectionName = 'freshsales';


/** List one page of contacts from an accessible view. */
export class ListContactsFlow implements Flow<ListContactsInput> {
  private readonly completed = new ListContactsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesListContactsTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<ListContactsInput> {
    const operation = newListContactsStep<ListContactsInput>({
      stepType: 'FreshsalesListContacts',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "List one page of contacts from an accessible view." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class ListContactsCompleted implements Step<QueryResult<ContactsPage>> {
  getStepType(): string { return 'FreshsalesListContactsCompleted'; }
  execute(context: Context, result: QueryResult<ContactsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List available sales account views. */
export class ListAccountViewsFlow implements Flow<ListAccountViewsInput> {
  private readonly completed = new ListAccountViewsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesListAccountViewsTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<ListAccountViewsInput> {
    const operation = newListAccountViewsStep<ListAccountViewsInput>({
      stepType: 'FreshsalesListAccountViews',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "List available sales account views." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class ListAccountViewsCompleted implements Step<QueryResult<CRMViews>> {
  getStepType(): string { return 'FreshsalesListAccountViewsCompleted'; }
  execute(context: Context, result: QueryResult<CRMViews>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one sales account identity and name. */
export class GetAccountFlow implements Flow<GetAccountInput> {
  private readonly completed = new GetAccountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesGetAccountTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<GetAccountInput> {
    const operation = newGetAccountStep<GetAccountInput>({
      stepType: 'FreshsalesGetAccount',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Read one sales account identity and name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class GetAccountCompleted implements Step<QueryResult<CRMRecordMetadata>> {
  getStepType(): string { return 'FreshsalesGetAccountCompleted'; }
  execute(context: Context, result: QueryResult<CRMRecordMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one page of sales accounts from a view. */
export class ListAccountsFlow implements Flow<ListAccountsInput> {
  private readonly completed = new ListAccountsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesListAccountsTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<ListAccountsInput> {
    const operation = newListAccountsStep<ListAccountsInput>({
      stepType: 'FreshsalesListAccounts',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "List one page of sales accounts from a view." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class ListAccountsCompleted implements Step<QueryResult<CRMRecordsPage>> {
  getStepType(): string { return 'FreshsalesListAccountsCompleted'; }
  execute(context: Context, result: QueryResult<CRMRecordsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List available deal views. */
export class ListDealViewsFlow implements Flow<ListDealViewsInput> {
  private readonly completed = new ListDealViewsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesListDealViewsTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<ListDealViewsInput> {
    const operation = newListDealViewsStep<ListDealViewsInput>({
      stepType: 'FreshsalesListDealViews',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "List available deal views." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class ListDealViewsCompleted implements Step<QueryResult<CRMViews>> {
  getStepType(): string { return 'FreshsalesListDealViewsCompleted'; }
  execute(context: Context, result: QueryResult<CRMViews>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one deal identity and name. */
export class GetDealFlow implements Flow<GetDealInput> {
  private readonly completed = new GetDealCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesGetDealTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<GetDealInput> {
    const operation = newGetDealStep<GetDealInput>({
      stepType: 'FreshsalesGetDeal',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Read one deal identity and name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class GetDealCompleted implements Step<QueryResult<CRMRecordMetadata>> {
  getStepType(): string { return 'FreshsalesGetDealCompleted'; }
  execute(context: Context, result: QueryResult<CRMRecordMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one page of deals from a view. */
export class ListDealsFlow implements Flow<ListDealsInput> {
  private readonly completed = new ListDealsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesListDealsTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<ListDealsInput> {
    const operation = newListDealsStep<ListDealsInput>({
      stepType: 'FreshsalesListDeals',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "List one page of deals from a view." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class ListDealsCompleted implements Step<QueryResult<CRMRecordsPage>> {
  getStepType(): string { return 'FreshsalesListDealsCompleted'; }
  execute(context: Context, result: QueryResult<CRMRecordsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one appointment by ID. */
export class GetAppointmentFlow implements Flow<GetAppointmentInput> {
  private readonly completed = new GetAppointmentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesGetAppointmentTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<GetAppointmentInput> {
    const operation = newGetAppointmentStep<GetAppointmentInput>({
      stepType: 'FreshsalesGetAppointment',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Read one appointment by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class GetAppointmentCompleted implements Step<QueryResult<AppointmentMetadata>> {
  getStepType(): string { return 'FreshsalesGetAppointmentCompleted'; }
  execute(context: Context, result: QueryResult<AppointmentMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List appointments with the required provider filter. */
export class ListAppointmentsFlow implements Flow<ListAppointmentsInput> {
  private readonly completed = new ListAppointmentsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesListAppointmentsTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<ListAppointmentsInput> {
    const operation = newListAppointmentsStep<ListAppointmentsInput>({
      stepType: 'FreshsalesListAppointments',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "List appointments with the required provider filter." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class ListAppointmentsCompleted implements Step<QueryResult<AppointmentPage>> {
  getStepType(): string { return 'FreshsalesListAppointmentsCompleted'; }
  execute(context: Context, result: QueryResult<AppointmentPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one sales activity by ID. */
export class GetSalesActivityFlow implements Flow<GetSalesActivityInput> {
  private readonly completed = new GetSalesActivityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesGetSalesActivityTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<GetSalesActivityInput> {
    const operation = newGetSalesActivityStep<GetSalesActivityInput>({
      stepType: 'FreshsalesGetSalesActivity',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "Read one sales activity by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class GetSalesActivityCompleted implements Step<QueryResult<SalesActivityMetadata>> {
  getStepType(): string { return 'FreshsalesGetSalesActivityCompleted'; }
  execute(context: Context, result: QueryResult<SalesActivityMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one page of sales activities. */
export class ListSalesActivitiesFlow implements Flow<ListSalesActivitiesInput> {
  private readonly completed = new ListSalesActivitiesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'FreshsalesListSalesActivitiesTypeScript'; }
  /** Register the Freshsales operation and completion Steps. */
  getSteps(): StepList<ListSalesActivitiesInput> {
    const operation = newListSalesActivitiesStep<ListSalesActivitiesInput>({
      stepType: 'FreshsalesListSalesActivities',
      annotations: { groupId: 'freshsales', groupLabel: 'Freshsales', explanation: "List one page of sales activities." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:freshsales group-label:"Freshsales"
// dex:explanation text:"Return the successful result."
class ListSalesActivitiesCompleted implements Step<QueryResult<SalesActivityPage>> {
  getStepType(): string { return 'FreshsalesListSalesActivitiesCompleted'; }
  execute(context: Context, result: QueryResult<SalesActivityPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
