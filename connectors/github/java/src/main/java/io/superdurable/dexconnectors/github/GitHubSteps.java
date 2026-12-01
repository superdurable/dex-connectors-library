// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Step factories for a named GitHub connection. */
public final class GitHubSteps {
  private GitHubSteps() {}

  /** Typed GetAuthenticatedProfile result containing the branch, value, receipt, and failure. */
  public static final class GetAuthenticatedProfileResult extends QueryResult<AuthenticatedProfile> {
    /** Restore a persisted GetAuthenticatedProfile result. */
    @JsonCreator
    public GetAuthenticatedProfileResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") AuthenticatedProfile value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure GetAuthenticatedProfile with a named connection, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, GetAuthenticatedProfileInput, AuthenticatedProfile, GetAuthenticatedProfileResult> newGetAuthenticatedProfileStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<GetAuthenticatedProfileInput, AuthenticatedProfile> operation, ConnectionRef connection, Function<I, GetAuthenticatedProfileInput> mapInput) {
    if (!GitHubClient.ID.equals(connection.getProvider()))
      throw new IllegalArgumentException("GitHub requires a GitHub connection");
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, GetAuthenticatedProfileResult::new);
  }

  /** Typed ListPublicRepositories result containing the branch, value, receipt, and failure. */
  public static final class ListPublicRepositoriesResult extends QueryResult<PublicRepositories> {
    /** Restore a persisted ListPublicRepositories result. */
    @JsonCreator
    public ListPublicRepositoriesResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") PublicRepositories value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure ListPublicRepositories with a named connection, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, ListPublicRepositoriesInput, PublicRepositories, ListPublicRepositoriesResult> newListPublicRepositoriesStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<ListPublicRepositoriesInput, PublicRepositories> operation, ConnectionRef connection, Function<I, ListPublicRepositoriesInput> mapInput) {
    if (!GitHubClient.ID.equals(connection.getProvider()))
      throw new IllegalArgumentException("GitHub requires a GitHub connection");
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, ListPublicRepositoriesResult::new);
  }

  /** Typed ListReleases result containing the branch, value, receipt, and failure. */
  public static final class ListReleasesResult extends QueryResult<ReleasePage> {
    /** Restore a persisted ListReleases result. */
    @JsonCreator
    public ListReleasesResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") ReleasePage value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure ListReleases with a named connection, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, ListReleasesInput, ReleasePage, ListReleasesResult> newListReleasesStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<ListReleasesInput, ReleasePage> operation, ConnectionRef connection, Function<I, ListReleasesInput> mapInput) {
    if (!GitHubClient.ID.equals(connection.getProvider()))
      throw new IllegalArgumentException("GitHub requires a GitHub connection");
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, ListReleasesResult::new);
  }

  /** Typed ListMergedPullRequests result containing the branch, value, receipt, and failure. */
  public static final class ListMergedPullRequestsResult extends QueryResult<MergedPullRequestPage> {
    /** Restore a persisted ListMergedPullRequests result. */
    @JsonCreator
    public ListMergedPullRequestsResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") MergedPullRequestPage value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure ListMergedPullRequests with a named connection, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, ListMergedPullRequestsInput, MergedPullRequestPage, ListMergedPullRequestsResult> newListMergedPullRequestsStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<ListMergedPullRequestsInput, MergedPullRequestPage> operation, ConnectionRef connection, Function<I, ListMergedPullRequestsInput> mapInput) {
    if (!GitHubClient.ID.equals(connection.getProvider()))
      throw new IllegalArgumentException("GitHub requires a GitHub connection");
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, ListMergedPullRequestsResult::new);
  }

  /** Typed ListPullRequestFiles result containing the branch, value, receipt, and failure. */
  public static final class ListPullRequestFilesResult extends QueryResult<PullRequestFilePage> {
    /** Restore a persisted ListPullRequestFiles result. */
    @JsonCreator
    public ListPullRequestFilesResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") PullRequestFilePage value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure ListPullRequestFiles with a named connection, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, ListPullRequestFilesInput, PullRequestFilePage, ListPullRequestFilesResult> newListPullRequestFilesStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<ListPullRequestFilesInput, PullRequestFilePage> operation, ConnectionRef connection, Function<I, ListPullRequestFilesInput> mapInput) {
    if (!GitHubClient.ID.equals(connection.getProvider()))
      throw new IllegalArgumentException("GitHub requires a GitHub connection");
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, ListPullRequestFilesResult::new);
  }

  /** Typed ListCommits result containing the branch, value, receipt, and failure. */
  public static final class ListCommitsResult extends QueryResult<CommitPage> {
    /** Restore a persisted ListCommits result. */
    @JsonCreator
    public ListCommitsResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") CommitPage value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure ListCommits with a named connection, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, ListCommitsInput, CommitPage, ListCommitsResult> newListCommitsStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<ListCommitsInput, CommitPage> operation, ConnectionRef connection, Function<I, ListCommitsInput> mapInput) {
    if (!GitHubClient.ID.equals(connection.getProvider()))
      throw new IllegalArgumentException("GitHub requires a GitHub connection");
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, ListCommitsResult::new);
  }

  /** Typed ListIssues result containing the branch, value, receipt, and failure. */
  public static final class ListIssuesResult extends QueryResult<IssuePage> {
    /** Restore a persisted ListIssues result. */
    @JsonCreator
    public ListIssuesResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") IssuePage value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure ListIssues with a named connection, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, ListIssuesInput, IssuePage, ListIssuesResult> newListIssuesStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<ListIssuesInput, IssuePage> operation, ConnectionRef connection, Function<I, ListIssuesInput> mapInput) {
    if (!GitHubClient.ID.equals(connection.getProvider()))
      throw new IllegalArgumentException("GitHub requires a GitHub connection");
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, ListIssuesResult::new);
  }

  /** Typed SetIssueState result containing the branch, value, receipt, and failure. */
  public static final class SetIssueStateResult extends MutationResult<UpdatedIssueState> {
    /** Restore a persisted SetIssueState result. */
    @JsonCreator
    public SetIssueStateResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") UpdatedIssueState value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure SetIssueState with a named connection, input mapping and branch targets. */
  public static <I> MutationStep.ConfigBuilder<I, SetIssueStateInput, UpdatedIssueState, SetIssueStateResult> newSetIssueStateStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Mutation<SetIssueStateInput, UpdatedIssueState> operation, ConnectionRef connection, Function<I, SetIssueStateInput> mapInput) {
    if (!GitHubClient.ID.equals(connection.getProvider()))
      throw new IllegalArgumentException("GitHub requires a GitHub connection");
    return MutationStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, SetIssueStateResult::new);
  }

  /** Typed ReplaceIssueLabels result containing the branch, value, receipt, and failure. */
  public static final class ReplaceIssueLabelsResult extends MutationResult<ReplacedIssueLabels> {
    /** Restore a persisted ReplaceIssueLabels result. */
    @JsonCreator
    public ReplaceIssueLabelsResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") ReplacedIssueLabels value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure ReplaceIssueLabels with a named connection, input mapping and branch targets. */
  public static <I> MutationStep.ConfigBuilder<I, ReplaceIssueLabelsInput, ReplacedIssueLabels, ReplaceIssueLabelsResult> newReplaceIssueLabelsStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Mutation<ReplaceIssueLabelsInput, ReplacedIssueLabels> operation, ConnectionRef connection, Function<I, ReplaceIssueLabelsInput> mapInput) {
    if (!GitHubClient.ID.equals(connection.getProvider()))
      throw new IllegalArgumentException("GitHub requires a GitHub connection");
    return MutationStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, ReplaceIssueLabelsResult::new);
  }

  /** Typed CreateIssue result containing the branch, value, receipt, and failure. */
  public static final class CreateIssueResult extends MutationResult<CreatedIssue> {
    /** Restore a persisted CreateIssue result. */
    @JsonCreator
    public CreateIssueResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") CreatedIssue value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure CreateIssue with a named connection, input mapping and branch targets. */
  public static <I> MutationStep.ConfigBuilder<I, CreateIssueInput, CreatedIssue, CreateIssueResult> newCreateIssueStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Mutation<CreateIssueInput, CreatedIssue> operation, ConnectionRef connection, Function<I, CreateIssueInput> mapInput) {
    if (!GitHubClient.ID.equals(connection.getProvider()))
      throw new IllegalArgumentException("GitHub requires a GitHub connection");
    return MutationStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, CreateIssueResult::new);
  }

  /** Typed CreateIssueComment result containing the branch, value, receipt, and failure. */
  public static final class CreateIssueCommentResult extends MutationResult<CreatedIssueComment> {
    /** Restore a persisted CreateIssueComment result. */
    @JsonCreator
    public CreateIssueCommentResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") CreatedIssueComment value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure CreateIssueComment with a named connection, input mapping and branch targets. */
  public static <I> MutationStep.ConfigBuilder<I, CreateIssueCommentInput, CreatedIssueComment, CreateIssueCommentResult> newCreateIssueCommentStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Mutation<CreateIssueCommentInput, CreatedIssueComment> operation, ConnectionRef connection, Function<I, CreateIssueCommentInput> mapInput) {
    if (!GitHubClient.ID.equals(connection.getProvider()))
      throw new IllegalArgumentException("GitHub requires a GitHub connection");
    return MutationStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, CreateIssueCommentResult::new);
  }

}
