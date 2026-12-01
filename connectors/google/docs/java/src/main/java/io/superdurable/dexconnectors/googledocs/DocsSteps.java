// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Query Step factories for Google Docs. */
public final class DocsSteps {
  private DocsSteps() {}

  /** Typed document text result with its selected branch, receipt and failure. */
  public static final class DocumentTextResult extends QueryResult<GetDocumentTextOutput> {
    /** Restore the persisted Google Docs result. */
    @JsonCreator
    public DocumentTextResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") GetDocumentTextOutput value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /**
   * Configure the getDocumentText Query Step with its Google connection, input mapper and branch
   * targets.
   */
  public static <I>
      QueryStep.ConfigBuilder<I, GetDocumentTextInput, GetDocumentTextOutput, DocumentTextResult>
          newGetDocumentTextStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<GetDocumentTextInput, GetDocumentTextOutput> operation,
              ConnectionRef connection,
              Function<I, GetDocumentTextInput> mapInput) {
    if (!"google".equals(connection.getProvider()))
      throw new IllegalArgumentException("Google Docs requires a Google connection");
    return QueryStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, DocumentTextResult::new);
  }
}
