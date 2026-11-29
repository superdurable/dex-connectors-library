// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.greenhouse;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.greenhouse.GreenhouseCandidates.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected candidate. */
public final class GetCandidateFlow implements Flow<GetCandidateInput> {
    private final QueryStep<
                    GetCandidateInput, GetCandidateInput, CandidateProfile, GetCandidateResult>
            query;
    private final ReturnCandidateProfile complete = new ReturnCandidateProfile();

    /** Bind the Greenhouse query when the Worker registers this Flow. */
    public GetCandidateFlow(Query<GetCandidateInput, CandidateProfile> operation) {
        query =
                new QueryStep<
                        GetCandidateInput, GetCandidateInput, CandidateProfile, GetCandidateResult>(
                        GreenhouseCandidates.newGetCandidateStep(
                                        "GetCandidate",
                                        GetCandidateInput.class,
                                        new StepAnnotations(
                                                "candidates",
                                                "CandidateProfiles",
                                                "Read the selected candidate."),
                                        operation,
                                        new ConnectionRef("greenhouse", "greenhouse"),
                                        input -> input)
                                .branch("found", ReturnCandidateProfile.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGreenhouseGetCandidate";
    }

    @Override
    public StepList<GetCandidateInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:candidates group-label:"CandidateProfiles"
    // dex:explanation text:"Return the selected candidate fields."
    public static final class ReturnCandidateProfile implements Step<GetCandidateResult> {
        @Override
        public Class<GetCandidateResult> getInputType() {
            return GetCandidateResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetCandidateResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
