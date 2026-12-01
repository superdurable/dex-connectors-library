// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.linkedin.ProfileSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the connected member profile. */
public final class GetAuthenticatedProfileFlow implements Flow<GetAuthenticatedProfileInput> {
  private final QueryStep<
          GetAuthenticatedProfileInput,
          GetAuthenticatedProfileInput,
          AuthenticatedProfile,
          GetAuthenticatedProfileResult>
      query;
  private final ReturnAuthenticatedProfile complete = new ReturnAuthenticatedProfile();

  /** Bind the LinkedIn query when the Worker registers this Flow. */
  public GetAuthenticatedProfileFlow(
      Query<GetAuthenticatedProfileInput, AuthenticatedProfile> operation) {
    query =
        new QueryStep<
            GetAuthenticatedProfileInput,
            GetAuthenticatedProfileInput,
            AuthenticatedProfile,
            GetAuthenticatedProfileResult>(
            ProfileSteps.newGetAuthenticatedProfileStep(
                    "GetAuthenticatedProfile",
                    GetAuthenticatedProfileInput.class,
                    new StepAnnotations(
                        "profiles", "LinkedIn profiles", "Read the connected member profile."),
                    operation,
                    new ConnectionRef("linkedin", "linkedin-profile"),
                    input -> input)
                .branch("profileLoaded", ReturnAuthenticatedProfile.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaLinkedInGetAuthenticatedProfile";
  }

  @Override
  public StepList<GetAuthenticatedProfileInput> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:profiles group-label:"LinkedIn profiles"
  // dex:explanation text:"Return the verified member profile."
  public static final class ReturnAuthenticatedProfile
      implements Step<GetAuthenticatedProfileResult> {
    @Override
    public Class<GetAuthenticatedProfileResult> getInputType() {
      return GetAuthenticatedProfileResult.class;
    }

    @Override
    public StepDecision execute(Context context, GetAuthenticatedProfileResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
