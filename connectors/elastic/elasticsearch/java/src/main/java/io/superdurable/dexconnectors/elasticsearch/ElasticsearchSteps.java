// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for Elasticsearch. */
public final class ElasticsearchSteps {
  private ElasticsearchSteps() {}

  /** Concrete Dex Step input for a UpdateDocument result. */
  public static final class UpdateDocumentResult extends MutationResult<IndexedDocument> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public UpdateDocumentResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") IndexedDocument value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the UpdateDocument mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, UpdateDocumentInput, IndexedDocument, UpdateDocumentResult>
          newUpdateDocumentStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Mutation<UpdateDocumentInput, IndexedDocument> operation,
              ConnectionRef connection,
              Function<I, UpdateDocumentInput> mapInput) {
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
        UpdateDocumentResult::new);
  }

  /** Concrete Dex Step input for a CreateDocument result. */
  public static final class CreateDocumentResult extends MutationResult<IndexedDocument> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public CreateDocumentResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") IndexedDocument value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the CreateDocument mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, CreateDocumentInput, IndexedDocument, CreateDocumentResult>
          newCreateDocumentStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Mutation<CreateDocumentInput, IndexedDocument> operation,
              ConnectionRef connection,
              Function<I, CreateDocumentInput> mapInput) {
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
        CreateDocumentResult::new);
  }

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

  /** Concrete Dex Step input for a CreateIndex result. */
  public static final class CreateIndexResult extends MutationResult<IndexResult> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public CreateIndexResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") IndexResult value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the CreateIndex mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, IndexNameInput, IndexResult, CreateIndexResult>
          newCreateIndexStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Mutation<IndexNameInput, IndexResult> operation,
              ConnectionRef connection,
              Function<I, IndexNameInput> mapInput) {
    if (!"elasticsearch".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Elasticsearch connection provider is invalid");
    }
    return MutationStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, CreateIndexResult::new);
  }

  /** Concrete Dex Step input for a DeleteIndex result. */
  public static final class DeleteIndexResult extends MutationResult<IndexResult> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public DeleteIndexResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") IndexResult value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the DeleteIndex mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, IndexNameInput, IndexResult, DeleteIndexResult>
          newDeleteIndexStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Mutation<IndexNameInput, IndexResult> operation,
              ConnectionRef connection,
              Function<I, IndexNameInput> mapInput) {
    if (!"elasticsearch".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Elasticsearch connection provider is invalid");
    }
    return MutationStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, DeleteIndexResult::new);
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

  /** Concrete Dex Step input for a GetIndex result. */
  public static final class GetIndexResult extends QueryResult<IndexDetails> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public GetIndexResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") IndexDetails value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the GetIndex query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, IndexNameInput, IndexDetails, GetIndexResult> newGetIndexStep(
          String stepType,
          Class<I> inputType,
          StepAnnotations annotations,
          Query<IndexNameInput, IndexDetails> operation,
          ConnectionRef connection,
          Function<I, IndexNameInput> mapInput) {
    if (!"elasticsearch".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Elasticsearch connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, GetIndexResult::new);
  }

  /** Concrete Dex Step input for a ListIndices result. */
  public static final class ListIndicesResult extends QueryResult<IndexList> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ListIndicesResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") IndexList value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the ListIndices query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, ListIndicesInput, IndexList, ListIndicesResult> newListIndicesStep(
          String stepType,
          Class<I> inputType,
          StepAnnotations annotations,
          Query<ListIndicesInput, IndexList> operation,
          ConnectionRef connection,
          Function<I, ListIndicesInput> mapInput) {
    if (!"elasticsearch".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Elasticsearch connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, ListIndicesResult::new);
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
