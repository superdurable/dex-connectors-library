// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for Elasticsearch. */
public final class ElasticsearchSteps {
  private ElasticsearchSteps() {}

  /** Concrete Dex Step input for a IndexDocument result. */
  public static final class IndexDocumentResult extends MutationResult<IndexedDocument> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public IndexDocumentResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") IndexedDocument value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the IndexDocument mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, IndexDocumentInput, IndexedDocument, IndexDocumentResult>
          newIndexDocumentStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Mutation<IndexDocumentInput, IndexedDocument> operation,
              ConnectionRef connection,
              Function<I, IndexDocumentInput> mapInput) {
    if (!"elasticsearch".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Elasticsearch connection provider is invalid");
    }
    return MutationStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        IndexDocumentResult::new);
  }

  /** Concrete Dex Step input for a DeleteDocument result. */
  public static final class DeleteDocumentResult extends MutationResult<DeletedDocument> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public DeleteDocumentResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") DeletedDocument value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the DeleteDocument mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, DeleteDocumentInput, DeletedDocument, DeleteDocumentResult>
          newDeleteDocumentStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Mutation<DeleteDocumentInput, DeletedDocument> operation,
              ConnectionRef connection,
              Function<I, DeleteDocumentInput> mapInput) {
    if (!"elasticsearch".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Elasticsearch connection provider is invalid");
    }
    return MutationStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        DeleteDocumentResult::new);
  }

  /** Concrete Dex Step input for a GetDocument result. */
  public static final class GetDocumentResult extends QueryResult<RetrievedDocument> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public GetDocumentResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") RetrievedDocument value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the GetDocument query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, GetDocumentInput, RetrievedDocument, GetDocumentResult>
          newGetDocumentStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<GetDocumentInput, RetrievedDocument> operation,
              ConnectionRef connection,
              Function<I, GetDocumentInput> mapInput) {
    if (!"elasticsearch".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Elasticsearch connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, GetDocumentResult::new);
  }

  /** Concrete Dex Step input for a SearchDocuments result. */
  public static final class SearchDocumentsResult extends QueryResult<SearchPage> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public SearchDocumentsResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") SearchPage value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the SearchDocuments query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, SearchDocumentsInput, SearchPage, SearchDocumentsResult>
          newSearchDocumentsStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<SearchDocumentsInput, SearchPage> operation,
              ConnectionRef connection,
              Function<I, SearchDocumentsInput> mapInput) {
    if (!"elasticsearch".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Elasticsearch connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        SearchDocumentsResult::new);
  }
}
