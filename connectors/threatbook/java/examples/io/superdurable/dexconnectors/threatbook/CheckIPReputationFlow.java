// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.threatbook;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.threatbook.CheckIPReputationFlow.CheckIPReputationRequest;
import io.superdurable.dexconnectors.threatbook.ReputationSteps.*;

/** Check IP reputation. */
public final class CheckIPReputationFlow implements Flow<CheckIPReputationRequest> {
  /** Form input for this ThreatBook Flow. */
  public static final class CheckIPReputationRequest {
    /** Single inbound IP address. */
    public String ipAddress;
  }

  private final QueryStep<
          CheckIPReputationRequest,
          CheckIPReputationInput,
          CheckIPReputationOutput,
          CheckIPReputationResult>
      query;
  private final ReturnCheckIPReputationOutput complete = new ReturnCheckIPReputationOutput();

  /** Bind the ThreatBook query when the Worker registers this Flow. */
  public CheckIPReputationFlow(Query<CheckIPReputationInput, CheckIPReputationOutput> operation) {
    query =
        new QueryStep<
            CheckIPReputationRequest,
            CheckIPReputationInput,
            CheckIPReputationOutput,
            CheckIPReputationResult>(
            ReputationSteps.newCheckIPReputationStep(
                    "CheckIPReputation",
                    CheckIPReputationRequest.class,
                    new StepAnnotations(
                        "reputation", "ThreatBook IP reputation", "Check IP reputation."),
                    operation,
                    new ConnectionRef("threatbook", "threatbook"),
                    input -> new CheckIPReputationInput(input.ipAddress))
                .branch("found", ReturnCheckIPReputationOutput.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaThreatBookCheckIPReputation";
  }

  @Override
  public StepList<CheckIPReputationRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:reputation group-label:"ThreatBook IP reputation"
  // dex:explanation text:"Return the IP reputation verdict."
  public static final class ReturnCheckIPReputationOutput implements Step<CheckIPReputationResult> {
    @Override
    public Class<CheckIPReputationResult> getInputType() {
      return CheckIPReputationResult.class;
    }

    @Override
    public StepDecision execute(Context context, CheckIPReputationResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
