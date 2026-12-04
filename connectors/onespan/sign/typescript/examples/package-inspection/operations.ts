// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newAddSignerStep,
  newCreateDraftPackageStep,
  newDeletePackageStep,
  newGetSignerRoleStep,
  newListPackagesStep,
  newListSignerRolesStep,
  newRemoveSignerStep,
  newSendPackageStep,
  newTrashPackageStep,
  newUpdatePackageNameStep,
  newUpdateSignerStep,
  type AddSignerInput,
  type Connection,
  type CreateDraftPackageInput,
  type CreatedPackage,
  type DeletePackageInput,
  type DeletedPackage,
  type GetSignerRoleInput,
  type ListPackagesInput,
  type ListSignerRolesInput,
  type PackagesPage,
  type RemoveSignerInput,
  type SendPackageInput,
  type SentPackage,
  type SignerRoleID,
  type SignerRoleIDsPage,
  type TrashPackageInput,
  type TrashedPackage,
  type UpdatePackageNameInput,
  type UpdateSignerInput,
  type UpdatedPackage,
} from '@superdurable/connector-onespan-sign';

const ConnectionName = 'onespan-sign';


/** List transaction packages by status. */
export class ListPackagesFlow implements Flow<ListPackagesInput> {
  private readonly completed = new ListPackagesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneSpanSignListPackagesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListPackagesInput> {
    const operation = newListPackagesStep<ListPackagesInput>({
      stepType: 'OneSpanSignListPackages',
      inputCodec: exactIntegerJSONCodec<ListPackagesInput>(),
      annotations: { groupId: 'onespan-sign', groupLabel: 'OneSpan Sign',
        explanation: "List transaction packages by status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onespan-sign group-label:"OneSpan Sign"
// dex:explanation text:"Return the listed result."
class ListPackagesCompleted implements Step<QueryResult<PackagesPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<PackagesPage>>();
  getStepType(): string { return 'OneSpanSignListPackagesCompleted'; }
  execute(_context: Context, result: QueryResult<PackagesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a draft transaction package without documents. */
export class CreateDraftPackageFlow implements Flow<CreateDraftPackageInput> {
  private readonly completed = new CreateDraftPackageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneSpanSignCreateDraftPackageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateDraftPackageInput> {
    const operation = newCreateDraftPackageStep<CreateDraftPackageInput>({
      stepType: 'OneSpanSignCreateDraftPackage',
      annotations: { groupId: 'onespan-sign', groupLabel: 'OneSpan Sign',
        explanation: "Create a draft transaction package without documents." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onespan-sign group-label:"OneSpan Sign"
// dex:explanation text:"Return the created result."
class CreateDraftPackageCompleted implements Step<MutationResult<CreatedPackage>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CreatedPackage>>();
  getStepType(): string { return 'OneSpanSignCreateDraftPackageCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedPackage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set the name of a draft transaction package. */
export class UpdatePackageNameFlow implements Flow<UpdatePackageNameInput> {
  private readonly completed = new UpdatePackageNameCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneSpanSignUpdatePackageNameTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdatePackageNameInput> {
    const operation = newUpdatePackageNameStep<UpdatePackageNameInput>({
      stepType: 'OneSpanSignUpdatePackageName',
      annotations: { groupId: 'onespan-sign', groupLabel: 'OneSpan Sign',
        explanation: "Set the name of a draft transaction package." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onespan-sign group-label:"OneSpan Sign"
// dex:explanation text:"Return the provider result."
class UpdatePackageNameCompleted implements Step<MutationResult<UpdatedPackage>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<UpdatedPackage>>();
  getStepType(): string { return 'OneSpanSignUpdatePackageNameCompleted'; }
  execute(_context: Context, result: MutationResult<UpdatedPackage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Send a prepared transaction for signing. */
export class SendPackageFlow implements Flow<SendPackageInput> {
  private readonly completed = new SendPackageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneSpanSignSendPackageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendPackageInput> {
    const operation = newSendPackageStep<SendPackageInput>({
      stepType: 'OneSpanSignSendPackage',
      annotations: { groupId: 'onespan-sign', groupLabel: 'OneSpan Sign',
        explanation: "Send a prepared transaction for signing." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onespan-sign group-label:"OneSpan Sign"
// dex:explanation text:"Return the sent result."
class SendPackageCompleted implements Step<MutationResult<SentPackage>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentPackage>>();
  getStepType(): string { return 'OneSpanSignSendPackageCompleted'; }
  execute(_context: Context, result: MutationResult<SentPackage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Move a transaction to Trash. */
export class TrashPackageFlow implements Flow<TrashPackageInput> {
  private readonly completed = new TrashPackageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneSpanSignTrashPackageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TrashPackageInput> {
    const operation = newTrashPackageStep<TrashPackageInput>({
      stepType: 'OneSpanSignTrashPackage',
      annotations: { groupId: 'onespan-sign', groupLabel: 'OneSpan Sign',
        explanation: "Move a transaction to Trash." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      trashed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onespan-sign group-label:"OneSpan Sign"
// dex:explanation text:"Return the trashed result."
class TrashPackageCompleted implements Step<MutationResult<TrashedPackage>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<TrashedPackage>>();
  getStepType(): string { return 'OneSpanSignTrashPackageCompleted'; }
  execute(_context: Context, result: MutationResult<TrashedPackage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Permanently delete a transaction package. */
export class DeletePackageFlow implements Flow<DeletePackageInput> {
  private readonly completed = new DeletePackageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneSpanSignDeletePackageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeletePackageInput> {
    const operation = newDeletePackageStep<DeletePackageInput>({
      stepType: 'OneSpanSignDeletePackage',
      annotations: { groupId: 'onespan-sign', groupLabel: 'OneSpan Sign',
        explanation: "Permanently delete a transaction package." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onespan-sign group-label:"OneSpan Sign"
// dex:explanation text:"Return the deleted result."
class DeletePackageCompleted implements Step<MutationResult<DeletedPackage>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedPackage>>();
  getStepType(): string { return 'OneSpanSignDeletePackageCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedPackage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List signer role IDs in a transaction. */
export class ListSignerRolesFlow implements Flow<ListSignerRolesInput> {
  private readonly completed = new ListSignerRolesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneSpanSignListSignerRolesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListSignerRolesInput> {
    const operation = newListSignerRolesStep<ListSignerRolesInput>({
      stepType: 'OneSpanSignListSignerRoles',
      annotations: { groupId: 'onespan-sign', groupLabel: 'OneSpan Sign',
        explanation: "List signer role IDs in a transaction." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onespan-sign group-label:"OneSpan Sign"
// dex:explanation text:"Return the listed result."
class ListSignerRolesCompleted implements Step<QueryResult<SignerRoleIDsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SignerRoleIDsPage>>();
  getStepType(): string { return 'OneSpanSignListSignerRolesCompleted'; }
  execute(_context: Context, result: QueryResult<SignerRoleIDsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Check one signer role without returning identity details. */
export class GetSignerRoleFlow implements Flow<GetSignerRoleInput> {
  private readonly completed = new GetSignerRoleCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneSpanSignGetSignerRoleTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetSignerRoleInput> {
    const operation = newGetSignerRoleStep<GetSignerRoleInput>({
      stepType: 'OneSpanSignGetSignerRole',
      annotations: { groupId: 'onespan-sign', groupLabel: 'OneSpan Sign',
        explanation: "Check one signer role without returning identity details." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onespan-sign group-label:"OneSpan Sign"
// dex:explanation text:"Return the found result."
class GetSignerRoleCompleted implements Step<QueryResult<SignerRoleID>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SignerRoleID>>();
  getStepType(): string { return 'OneSpanSignGetSignerRoleCompleted'; }
  execute(_context: Context, result: QueryResult<SignerRoleID>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Add one named signer role to a draft package. */
export class AddSignerFlow implements Flow<AddSignerInput> {
  private readonly completed = new AddSignerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneSpanSignAddSignerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<AddSignerInput> {
    const operation = newAddSignerStep<AddSignerInput>({
      stepType: 'OneSpanSignAddSigner',
      annotations: { groupId: 'onespan-sign', groupLabel: 'OneSpan Sign',
        explanation: "Add one named signer role to a draft package." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      added: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onespan-sign group-label:"OneSpan Sign"
// dex:explanation text:"Return the added result."
class AddSignerCompleted implements Step<MutationResult<SignerRoleID>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SignerRoleID>>();
  getStepType(): string { return 'OneSpanSignAddSignerCompleted'; }
  execute(_context: Context, result: MutationResult<SignerRoleID>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set a draft signer role's identity fields. */
export class UpdateSignerFlow implements Flow<UpdateSignerInput> {
  private readonly completed = new UpdateSignerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneSpanSignUpdateSignerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateSignerInput> {
    const operation = newUpdateSignerStep<UpdateSignerInput>({
      stepType: 'OneSpanSignUpdateSigner',
      annotations: { groupId: 'onespan-sign', groupLabel: 'OneSpan Sign',
        explanation: "Set a draft signer role's identity fields." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onespan-sign group-label:"OneSpan Sign"
// dex:explanation text:"Return the provider result."
class UpdateSignerCompleted implements Step<MutationResult<SignerRoleID>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SignerRoleID>>();
  getStepType(): string { return 'OneSpanSignUpdateSignerCompleted'; }
  execute(_context: Context, result: MutationResult<SignerRoleID>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove one signer role from a draft package. */
export class RemoveSignerFlow implements Flow<RemoveSignerInput> {
  private readonly completed = new RemoveSignerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneSpanSignRemoveSignerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<RemoveSignerInput> {
    const operation = newRemoveSignerStep<RemoveSignerInput>({
      stepType: 'OneSpanSignRemoveSigner',
      annotations: { groupId: 'onespan-sign', groupLabel: 'OneSpan Sign',
        explanation: "Remove one signer role from a draft package." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      removed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onespan-sign group-label:"OneSpan Sign"
// dex:explanation text:"Return the removed result."
class RemoveSignerCompleted implements Step<MutationResult<SignerRoleID>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SignerRoleID>>();
  getStepType(): string { return 'OneSpanSignRemoveSignerCompleted'; }
  execute(_context: Context, result: MutationResult<SignerRoleID>): StepDecision {
    return gracefulComplete(result.value);
  }
}
