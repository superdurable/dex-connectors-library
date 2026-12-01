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

}
