// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for Airtable. */
public final class RecordSteps {
  private RecordSteps() {}

  /** Concrete Dex Step input for a GetRecord result. */
  public static final class GetRecordResult extends QueryResult<Record> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public GetRecordResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") Record value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the GetRecord query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, GetRecordInput, Record, GetRecordResult> newGetRecordStep(
          String stepType,
          Class<I> inputType,
          StepAnnotations annotations,
          Query<GetRecordInput, Record> operation,
          ConnectionRef connection,
          Function<I, GetRecordInput> mapInput) {
    if (!"airtable".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Airtable connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, GetRecordResult::new);
  }

  /** Concrete Dex Step input for a ListRecords result. */
  public static final class ListRecordsResult extends QueryResult<RecordPage> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ListRecordsResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") RecordPage value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the ListRecords query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, ListRecordsInput, RecordPage, ListRecordsResult>
          newListRecordsStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<ListRecordsInput, RecordPage> operation,
              ConnectionRef connection,
              Function<I, ListRecordsInput> mapInput) {
    if (!"airtable".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Airtable connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, ListRecordsResult::new);
  }

  /** Concrete Dex Step input for a DeleteRecord result. */
  public static final class DeleteRecordResult extends MutationResult<DeletedRecord> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public DeleteRecordResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") DeletedRecord value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the DeleteRecord mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, DeleteRecordInput, DeletedRecord, DeleteRecordResult>
          newDeleteRecordStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Mutation<DeleteRecordInput, DeletedRecord> operation,
              ConnectionRef connection,
              Function<I, DeleteRecordInput> mapInput) {
    if (!"airtable".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Airtable connection provider is invalid");
    }
    return MutationStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, DeleteRecordResult::new);
  }

  /** Concrete Dex Step input for a CreateRecord result. */
  public static final class CreateRecordResult extends MutationResult<Record> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public CreateRecordResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") Record value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the CreateRecord mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, CreateRecordInput, Record, CreateRecordResult>
          newCreateRecordStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Mutation<CreateRecordInput, Record> operation,
              ConnectionRef connection,
              Function<I, CreateRecordInput> mapInput) {
    if (!"airtable".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Airtable connection provider is invalid");
    }
    return MutationStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, CreateRecordResult::new);
  }

  /** Concrete Dex Step input for an UpsertRecords result. */
  public static final class UpsertRecordsResult extends MutationResult<UpsertedRecords> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public UpsertRecordsResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") UpsertedRecords value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the UpsertRecords mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, UpsertRecordsInput, UpsertedRecords, UpsertRecordsResult>
          newUpsertRecordsStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Mutation<UpsertRecordsInput, UpsertedRecords> operation,
              ConnectionRef connection,
              Function<I, UpsertRecordsInput> mapInput) {
    if (!"airtable".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Airtable connection provider is invalid");
    }
    return MutationStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        UpsertRecordsResult::new);
  }

  /** Concrete Dex Step input for a UpdateRecords result. */
  public static final class UpdateRecordsResult extends MutationResult<UpdatedRecords> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public UpdateRecordsResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") UpdatedRecords value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the UpdateRecords mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, UpdateRecordsInput, UpdatedRecords, UpdateRecordsResult>
          newUpdateRecordsStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Mutation<UpdateRecordsInput, UpdatedRecords> operation,
              ConnectionRef connection,
              Function<I, UpdateRecordsInput> mapInput) {
    if (!"airtable".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Airtable connection provider is invalid");
    }
    return MutationStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        UpdateRecordsResult::new);
  }
}
