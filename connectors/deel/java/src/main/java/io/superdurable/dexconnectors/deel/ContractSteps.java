// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for Deel. */
public final class ContractSteps {
  private ContractSteps() {}

  /** Concrete Dex Step input for a GetContract result. */
  public static final class GetContractResult extends QueryResult<ContractStatus> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public GetContractResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") ContractStatus value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the GetContract query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, GetContractInput, ContractStatus, GetContractResult>
          newGetContractStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<GetContractInput, ContractStatus> operation,
              ConnectionRef connection,
              Function<I, GetContractInput> mapInput) {
    if (!"deel".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Deel connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, GetContractResult::new);
  }

  /** Concrete Dex Step input for a ListContracts result. */
  public static final class ListContractsResult extends QueryResult<ContractPage> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ListContractsResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") ContractPage value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the ListContracts query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, ListContractsInput, ContractPage, ListContractsResult>
          newListContractsStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<ListContractsInput, ContractPage> operation,
              ConnectionRef connection,
              Function<I, ListContractsInput> mapInput) {
    if (!"deel".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Deel connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        ListContractsResult::new);
  }

  /** Concrete Dex Step input for a ListContractTasks result. */
  public static final class ListContractTasksResult extends QueryResult<ContractTaskList> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ListContractTasksResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") ContractTaskList value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the ListContractTasks query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, ListContractTasksInput, ContractTaskList, ListContractTasksResult>
          newListContractTasksStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<ListContractTasksInput, ContractTaskList> operation,
              ConnectionRef connection,
              Function<I, ListContractTasksInput> mapInput) {
    if (!"deel".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Deel connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        ListContractTasksResult::new);
  }

  /** Concrete Dex Step input for a ListContractAmendments result. */
  public static final class ListContractAmendmentsResult
      extends QueryResult<ContractAmendmentPage> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ListContractAmendmentsResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") ContractAmendmentPage value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /**
   * Bind the ListContractAmendments query to a named connection and configure its branch targets.
   */
  public static <I>
      QueryStep.ConfigBuilder<
              I, ListContractAmendmentsInput, ContractAmendmentPage, ListContractAmendmentsResult>
          newListContractAmendmentsStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<ListContractAmendmentsInput, ContractAmendmentPage> operation,
              ConnectionRef connection,
              Function<I, ListContractAmendmentsInput> mapInput) {
    if (!"deel".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Deel connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        ListContractAmendmentsResult::new);
  }

  /** Concrete Dex Step input for a ListTerminationReasons result. */
  public static final class ListTerminationReasonsResult
      extends QueryResult<TerminationReasonPage> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ListTerminationReasonsResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") TerminationReasonPage value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /**
   * Bind the ListTerminationReasons query to a named connection and configure its branch targets.
   */
  public static <I>
      QueryStep.ConfigBuilder<
              I, ListTerminationReasonsInput, TerminationReasonPage, ListTerminationReasonsResult>
          newListTerminationReasonsStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<ListTerminationReasonsInput, TerminationReasonPage> operation,
              ConnectionRef connection,
              Function<I, ListTerminationReasonsInput> mapInput) {
    if (!"deel".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Deel connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        ListTerminationReasonsResult::new);
  }
}
