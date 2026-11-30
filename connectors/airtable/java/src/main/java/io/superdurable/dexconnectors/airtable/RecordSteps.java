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
}
