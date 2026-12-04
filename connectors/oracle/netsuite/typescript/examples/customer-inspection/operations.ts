// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCreateCustomerStep,
  newCreateVendorStep,
  newDeleteCustomerStep,
  newDeleteVendorStep,
  newGetVendorStep,
  newListCustomersStep,
  newListVendorsStep,
  newUpdateCustomerStep,
  newUpdateVendorStep,
  type Connection,
  type CreateCustomerInput,
  type CreateVendorInput,
  type CustomerList,
  type CustomerSummary,
  type GetCustomerInput,
  type GetVendorInput,
  type ListCustomersInput,
  type ListVendorsInput,
  type UpdateCustomerInput,
  type UpdateVendorInput,
  type VendorList,
  type VendorSummary,
} from '@superdurable/connector-oracle-netsuite';

const ConnectionName = 'oracle-netsuite';


/** List customer records with offset pagination. */
export class ListCustomersFlow implements Flow<ListCustomersInput> {
  private readonly completed = new ListCustomersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OracleNetSuiteListCustomersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCustomersInput> {
    const operation = newListCustomersStep<ListCustomersInput>({
      stepType: 'OracleNetSuiteListCustomers',
      inputCodec: exactIntegerJSONCodec<ListCustomersInput>(),
      annotations: { groupId: 'oracle-netsuite', groupLabel: 'Oracle NetSuite',
        explanation: "List customer records with offset pagination." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
// dex:explanation text:"Return the listed result."
class ListCustomersCompleted implements Step<QueryResult<CustomerList>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<CustomerList>>();
  getStepType(): string { return 'OracleNetSuiteListCustomersCompleted'; }
  execute(_context: Context, result: QueryResult<CustomerList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a company customer. */
export class CreateCustomerFlow implements Flow<CreateCustomerInput> {
  private readonly completed = new CreateCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OracleNetSuiteCreateCustomerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateCustomerInput> {
    const operation = newCreateCustomerStep<CreateCustomerInput>({
      stepType: 'OracleNetSuiteCreateCustomer',
      annotations: { groupId: 'oracle-netsuite', groupLabel: 'Oracle NetSuite',
        explanation: "Create a company customer." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
// dex:explanation text:"Return the created result."
class CreateCustomerCompleted implements Step<MutationResult<CustomerSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CustomerSummary>>();
  getStepType(): string { return 'OracleNetSuiteCreateCustomerCompleted'; }
  execute(_context: Context, result: MutationResult<CustomerSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a customer's displayed entity ID. */
export class UpdateCustomerFlow implements Flow<UpdateCustomerInput> {
  private readonly completed = new UpdateCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OracleNetSuiteUpdateCustomerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateCustomerInput> {
    const operation = newUpdateCustomerStep<UpdateCustomerInput>({
      stepType: 'OracleNetSuiteUpdateCustomer',
      annotations: { groupId: 'oracle-netsuite', groupLabel: 'Oracle NetSuite',
        explanation: "Replace a customer's displayed entity ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
// dex:explanation text:"Return the provider result."
class UpdateCustomerCompleted implements Step<MutationResult<CustomerSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CustomerSummary>>();
  getStepType(): string { return 'OracleNetSuiteUpdateCustomerCompleted'; }
  execute(_context: Context, result: MutationResult<CustomerSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a customer by internal ID. */
export class DeleteCustomerFlow implements Flow<GetCustomerInput> {
  private readonly completed = new DeleteCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OracleNetSuiteDeleteCustomerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetCustomerInput> {
    const operation = newDeleteCustomerStep<GetCustomerInput>({
      stepType: 'OracleNetSuiteDeleteCustomer',
      annotations: { groupId: 'oracle-netsuite', groupLabel: 'Oracle NetSuite',
        explanation: "Delete a customer by internal ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
// dex:explanation text:"Return the deleted result."
class DeleteCustomerCompleted implements Step<MutationResult<CustomerSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CustomerSummary>>();
  getStepType(): string { return 'OracleNetSuiteDeleteCustomerCompleted'; }
  execute(_context: Context, result: MutationResult<CustomerSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List vendor records with offset pagination. */
export class ListVendorsFlow implements Flow<ListVendorsInput> {
  private readonly completed = new ListVendorsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OracleNetSuiteListVendorsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListVendorsInput> {
    const operation = newListVendorsStep<ListVendorsInput>({
      stepType: 'OracleNetSuiteListVendors',
      inputCodec: exactIntegerJSONCodec<ListVendorsInput>(),
      annotations: { groupId: 'oracle-netsuite', groupLabel: 'Oracle NetSuite',
        explanation: "List vendor records with offset pagination." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
// dex:explanation text:"Return the listed result."
class ListVendorsCompleted implements Step<QueryResult<VendorList>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<VendorList>>();
  getStepType(): string { return 'OracleNetSuiteListVendorsCompleted'; }
  execute(_context: Context, result: QueryResult<VendorList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one vendor internal ID and entity name. */
export class GetVendorFlow implements Flow<GetVendorInput> {
  private readonly completed = new GetVendorCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OracleNetSuiteGetVendorTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetVendorInput> {
    const operation = newGetVendorStep<GetVendorInput>({
      stepType: 'OracleNetSuiteGetVendor',
      annotations: { groupId: 'oracle-netsuite', groupLabel: 'Oracle NetSuite',
        explanation: "Read one vendor internal ID and entity name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
// dex:explanation text:"Return the found result."
class GetVendorCompleted implements Step<QueryResult<VendorSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<VendorSummary>>();
  getStepType(): string { return 'OracleNetSuiteGetVendorCompleted'; }
  execute(_context: Context, result: QueryResult<VendorSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a company vendor. */
export class CreateVendorFlow implements Flow<CreateVendorInput> {
  private readonly completed = new CreateVendorCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OracleNetSuiteCreateVendorTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateVendorInput> {
    const operation = newCreateVendorStep<CreateVendorInput>({
      stepType: 'OracleNetSuiteCreateVendor',
      annotations: { groupId: 'oracle-netsuite', groupLabel: 'Oracle NetSuite',
        explanation: "Create a company vendor." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
// dex:explanation text:"Return the created result."
class CreateVendorCompleted implements Step<MutationResult<VendorSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<VendorSummary>>();
  getStepType(): string { return 'OracleNetSuiteCreateVendorCompleted'; }
  execute(_context: Context, result: MutationResult<VendorSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a vendor's displayed entity ID. */
export class UpdateVendorFlow implements Flow<UpdateVendorInput> {
  private readonly completed = new UpdateVendorCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OracleNetSuiteUpdateVendorTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateVendorInput> {
    const operation = newUpdateVendorStep<UpdateVendorInput>({
      stepType: 'OracleNetSuiteUpdateVendor',
      annotations: { groupId: 'oracle-netsuite', groupLabel: 'Oracle NetSuite',
        explanation: "Replace a vendor's displayed entity ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
// dex:explanation text:"Return the provider result."
class UpdateVendorCompleted implements Step<MutationResult<VendorSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<VendorSummary>>();
  getStepType(): string { return 'OracleNetSuiteUpdateVendorCompleted'; }
  execute(_context: Context, result: MutationResult<VendorSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a vendor by internal ID. */
export class DeleteVendorFlow implements Flow<GetVendorInput> {
  private readonly completed = new DeleteVendorCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OracleNetSuiteDeleteVendorTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetVendorInput> {
    const operation = newDeleteVendorStep<GetVendorInput>({
      stepType: 'OracleNetSuiteDeleteVendor',
      annotations: { groupId: 'oracle-netsuite', groupLabel: 'Oracle NetSuite',
        explanation: "Delete a vendor by internal ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:oracle-netsuite group-label:"Oracle NetSuite"
// dex:explanation text:"Return the deleted result."
class DeleteVendorCompleted implements Step<MutationResult<VendorSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<VendorSummary>>();
  getStepType(): string { return 'OracleNetSuiteDeleteVendorCompleted'; }
  execute(_context: Context, result: MutationResult<VendorSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}
