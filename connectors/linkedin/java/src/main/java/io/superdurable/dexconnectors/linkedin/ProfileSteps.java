// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for LinkedIn. */
public final class ProfileSteps {
  private ProfileSteps() {}

  /** Concrete Dex Step input for a GetAuthenticatedProfile result. */
  public static final class GetAuthenticatedProfileResult
      extends QueryResult<AuthenticatedProfile> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public GetAuthenticatedProfileResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") AuthenticatedProfile value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /**
   * Bind the GetAuthenticatedProfile query to a named connection and configure its branch targets.
   */
  public static <I>
      QueryStep.ConfigBuilder<
              I, GetAuthenticatedProfileInput, AuthenticatedProfile, GetAuthenticatedProfileResult>
          newGetAuthenticatedProfileStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<GetAuthenticatedProfileInput, AuthenticatedProfile> operation,
              ConnectionRef connection,
              Function<I, GetAuthenticatedProfileInput> mapInput) {
    if (!"linkedin".equals(connection.getProvider())) {
      throw new IllegalArgumentException("LinkedIn connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        GetAuthenticatedProfileResult::new);
  }
}
