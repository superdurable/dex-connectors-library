// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newCancelTransferStep,
  newCreateBalanceStep,
  newCreateQuoteStep,
  newCreateTransferStep,
  newGetBalanceStep,
  newGetExchangeRatesStep,
  newGetProfileStep,
  newGetQuoteStep,
  newListAvailableBalanceCurrenciesStep,
  newListBalancesStep,
  newListPayinCurrenciesStep,
  newListProfilesStep,
  newListRecipientsStep,
  type BalanceSummary,
  type BalancesOutput,
  type CancelTransferInput,
  type Connection,
  type CreateBalanceInput,
  type CreateQuoteInput,
  type CreateTransferInput,
  type ExchangeRatesOutput,
  type GetBalanceInput,
  type GetExchangeRatesInput,
  type GetProfileInput,
  type GetQuoteInput,
  type ListBalancesInput,
  type ListPayinCurrenciesInput,
  type ListProfilesInput,
  type ListRecipientsInput,
  type PayinCurrenciesOutput,
  type ProfileSummary,
  type ProfilesOutput,
  type QuoteSummary,
  type RecipientsOutput,
  type TransferStatus,
} from '@superdurable/connector-wise';

const ConnectionName = 'wise';


/** List accessible profile IDs and types without personal details. */
export class ListProfilesFlow implements Flow<ListProfilesInput> {
  private readonly completed = new ListProfilesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WiseListProfilesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListProfilesInput> {
    const operation = newListProfilesStep<ListProfilesInput>({
      stepType: 'WiseListProfiles',
      annotations: { groupId: 'wise', groupLabel: 'Wise',
        explanation: "List accessible profile IDs and types without personal details." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wise group-label:"Wise"
// dex:explanation text:"Return the listed result."
class ListProfilesCompleted implements Step<QueryResult<ProfilesOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<ProfilesOutput>>();
  getStepType(): string { return 'WiseListProfilesCompleted'; }
  execute(_context: Context, result: QueryResult<ProfilesOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Get a profile ID and type without personal details. */
export class GetProfileFlow implements Flow<GetProfileInput> {
  private readonly completed = new GetProfileCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WiseGetProfileTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetProfileInput> {
    const operation = newGetProfileStep<GetProfileInput>({
      stepType: 'WiseGetProfile',
      annotations: { groupId: 'wise', groupLabel: 'Wise',
        explanation: "Get a profile ID and type without personal details." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wise group-label:"Wise"
// dex:explanation text:"Return the found result."
class GetProfileCompleted implements Step<QueryResult<ProfileSummary>> {
  readonly inputCodec = jsonCodec<QueryResult<ProfileSummary>>();
  getStepType(): string { return 'WiseGetProfileCompleted'; }
  execute(_context: Context, result: QueryResult<ProfileSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Get one balance without bank account details. */
export class GetBalanceFlow implements Flow<GetBalanceInput> {
  private readonly completed = new GetBalanceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WiseGetBalanceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetBalanceInput> {
    const operation = newGetBalanceStep<GetBalanceInput>({
      stepType: 'WiseGetBalance',
      annotations: { groupId: 'wise', groupLabel: 'Wise',
        explanation: "Get one balance without bank account details." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wise group-label:"Wise"
// dex:explanation text:"Return the found result."
class GetBalanceCompleted implements Step<QueryResult<BalanceSummary>> {
  readonly inputCodec = jsonCodec<QueryResult<BalanceSummary>>();
  getStepType(): string { return 'WiseGetBalanceCompleted'; }
  execute(_context: Context, result: QueryResult<BalanceSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Open a standard or savings balance with Wise idempotency. */
export class CreateBalanceFlow implements Flow<CreateBalanceInput> {
  private readonly completed = new CreateBalanceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WiseCreateBalanceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateBalanceInput> {
    const operation = newCreateBalanceStep<CreateBalanceInput>({
      stepType: 'WiseCreateBalance',
      annotations: { groupId: 'wise', groupLabel: 'Wise',
        explanation: "Open a standard or savings balance with Wise idempotency." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wise group-label:"Wise"
// dex:explanation text:"Return the created result."
class CreateBalanceCompleted implements Step<MutationResult<BalanceSummary>> {
  readonly inputCodec = jsonCodec<MutationResult<BalanceSummary>>();
  getStepType(): string { return 'WiseCreateBalanceCompleted'; }
  execute(_context: Context, result: MutationResult<BalanceSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List balance IDs, currencies, types, and available amounts. */
export class ListBalancesFlow implements Flow<ListBalancesInput> {
  private readonly completed = new ListBalancesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WiseListBalancesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListBalancesInput> {
    const operation = newListBalancesStep<ListBalancesInput>({
      stepType: 'WiseListBalances',
      annotations: { groupId: 'wise', groupLabel: 'Wise',
        explanation: "List balance IDs, currencies, types, and available amounts." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wise group-label:"Wise"
// dex:explanation text:"Return the listed result."
class ListBalancesCompleted implements Step<QueryResult<BalancesOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<BalancesOutput>>();
  getStepType(): string { return 'WiseListBalancesCompleted'; }
  execute(_context: Context, result: QueryResult<BalancesOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List currencies available for Wise balance accounts. */
export class ListAvailableBalanceCurrenciesFlow implements Flow<ListPayinCurrenciesInput> {
  private readonly completed = new ListAvailableBalanceCurrenciesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WiseListAvailableBalanceCurrenciesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListPayinCurrenciesInput> {
    const operation = newListAvailableBalanceCurrenciesStep<ListPayinCurrenciesInput>({
      stepType: 'WiseListAvailableBalanceCurrencies',
      annotations: { groupId: 'wise', groupLabel: 'Wise',
        explanation: "List currencies available for Wise balance accounts." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wise group-label:"Wise"
// dex:explanation text:"Return the listed result."
class ListAvailableBalanceCurrenciesCompleted implements Step<QueryResult<PayinCurrenciesOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<PayinCurrenciesOutput>>();
  getStepType(): string { return 'WiseListAvailableBalanceCurrenciesCompleted'; }
  execute(_context: Context, result: QueryResult<PayinCurrenciesOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List balance currencies with bank account details support. */
export class ListPayinCurrenciesFlow implements Flow<ListPayinCurrenciesInput> {
  private readonly completed = new ListPayinCurrenciesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WiseListPayinCurrenciesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListPayinCurrenciesInput> {
    const operation = newListPayinCurrenciesStep<ListPayinCurrenciesInput>({
      stepType: 'WiseListPayinCurrencies',
      annotations: { groupId: 'wise', groupLabel: 'Wise',
        explanation: "List balance currencies with bank account details support." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wise group-label:"Wise"
// dex:explanation text:"Return the listed result."
class ListPayinCurrenciesCompleted implements Step<QueryResult<PayinCurrenciesOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<PayinCurrenciesOutput>>();
  getStepType(): string { return 'WiseListPayinCurrenciesCompleted'; }
  execute(_context: Context, result: QueryResult<PayinCurrenciesOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List recipient IDs and currencies without bank details. */
export class ListRecipientsFlow implements Flow<ListRecipientsInput> {
  private readonly completed = new ListRecipientsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WiseListRecipientsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListRecipientsInput> {
    const operation = newListRecipientsStep<ListRecipientsInput>({
      stepType: 'WiseListRecipients',
      annotations: { groupId: 'wise', groupLabel: 'Wise',
        explanation: "List recipient IDs and currencies without bank details." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wise group-label:"Wise"
// dex:explanation text:"Return the listed result."
class ListRecipientsCompleted implements Step<QueryResult<RecipientsOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<RecipientsOutput>>();
  getStepType(): string { return 'WiseListRecipientsCompleted'; }
  execute(_context: Context, result: QueryResult<RecipientsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Get the current rates for a currency pair. */
export class GetExchangeRatesFlow implements Flow<GetExchangeRatesInput> {
  private readonly completed = new GetExchangeRatesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WiseGetExchangeRatesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetExchangeRatesInput> {
    const operation = newGetExchangeRatesStep<GetExchangeRatesInput>({
      stepType: 'WiseGetExchangeRates',
      annotations: { groupId: 'wise', groupLabel: 'Wise',
        explanation: "Get the current rates for a currency pair." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wise group-label:"Wise"
// dex:explanation text:"Return the listed result."
class GetExchangeRatesCompleted implements Step<QueryResult<ExchangeRatesOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<ExchangeRatesOutput>>();
  getStepType(): string { return 'WiseGetExchangeRatesCompleted'; }
  execute(_context: Context, result: QueryResult<ExchangeRatesOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a profile quote for one currency pair and amount. */
export class CreateQuoteFlow implements Flow<CreateQuoteInput> {
  private readonly completed = new CreateQuoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WiseCreateQuoteTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateQuoteInput> {
    const operation = newCreateQuoteStep<CreateQuoteInput>({
      stepType: 'WiseCreateQuote',
      annotations: { groupId: 'wise', groupLabel: 'Wise',
        explanation: "Create a profile quote for one currency pair and amount." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wise group-label:"Wise"
// dex:explanation text:"Return the created result."
class CreateQuoteCompleted implements Step<MutationResult<QuoteSummary>> {
  readonly inputCodec = jsonCodec<MutationResult<QuoteSummary>>();
  getStepType(): string { return 'WiseCreateQuoteCompleted'; }
  execute(_context: Context, result: MutationResult<QuoteSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Get an authenticated quote without account details. */
export class GetQuoteFlow implements Flow<GetQuoteInput> {
  private readonly completed = new GetQuoteCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WiseGetQuoteTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetQuoteInput> {
    const operation = newGetQuoteStep<GetQuoteInput>({
      stepType: 'WiseGetQuote',
      annotations: { groupId: 'wise', groupLabel: 'Wise',
        explanation: "Get an authenticated quote without account details." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wise group-label:"Wise"
// dex:explanation text:"Return the found result."
class GetQuoteCompleted implements Step<QueryResult<QuoteSummary>> {
  readonly inputCodec = jsonCodec<QueryResult<QuoteSummary>>();
  getStepType(): string { return 'WiseGetQuoteCompleted'; }
  execute(_context: Context, result: QueryResult<QuoteSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create an unfunded transfer using a stable customer transaction ID. */
export class CreateTransferFlow implements Flow<CreateTransferInput> {
  private readonly completed = new CreateTransferCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WiseCreateTransferTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateTransferInput> {
    const operation = newCreateTransferStep<CreateTransferInput>({
      stepType: 'WiseCreateTransfer',
      annotations: { groupId: 'wise', groupLabel: 'Wise',
        explanation: "Create an unfunded transfer using a stable customer transaction ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wise group-label:"Wise"
// dex:explanation text:"Return the created result."
class CreateTransferCompleted implements Step<MutationResult<TransferStatus>> {
  readonly inputCodec = jsonCodec<MutationResult<TransferStatus>>();
  getStepType(): string { return 'WiseCreateTransferCompleted'; }
  execute(_context: Context, result: MutationResult<TransferStatus>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Cancel an unfunded transfer when Wise permits cancellation. */
export class CancelTransferFlow implements Flow<CancelTransferInput> {
  private readonly completed = new CancelTransferCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WiseCancelTransferTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CancelTransferInput> {
    const operation = newCancelTransferStep<CancelTransferInput>({
      stepType: 'WiseCancelTransfer',
      annotations: { groupId: 'wise', groupLabel: 'Wise',
        explanation: "Cancel an unfunded transfer when Wise permits cancellation." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      cancelled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wise group-label:"Wise"
// dex:explanation text:"Return the cancelled result."
class CancelTransferCompleted implements Step<MutationResult<TransferStatus>> {
  readonly inputCodec = jsonCodec<MutationResult<TransferStatus>>();
  getStepType(): string { return 'WiseCancelTransferCompleted'; }
  execute(_context: Context, result: MutationResult<TransferStatus>): StepDecision {
    return gracefulComplete(result.value);
  }
}
