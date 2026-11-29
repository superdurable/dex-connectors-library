// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.greenhouse;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.greenhouse.GreenhouseCandidates.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one page of candidates from Harvest. */
public final class ListCandidatesFlow implements Flow<ListCandidatesInput> {
    private final QueryStep<
                    ListCandidatesInput,
                    ListCandidatesInput,
                    CandidateProfilesPage,
                    ListCandidatesResult>
            query;
    private final ReturnCandidateProfilesPage complete = new ReturnCandidateProfilesPage();

    /** Bind the Greenhouse query when the Worker registers this Flow. */
    public ListCandidatesFlow(Query<ListCandidatesInput, CandidateProfilesPage> operation) {
        query =
                new QueryStep<
                        ListCandidatesInput,
                        ListCandidatesInput,
                        CandidateProfilesPage,
                        ListCandidatesResult>(
                        GreenhouseCandidates.newListCandidatesStep(
                                        "ListCandidates",
                                        ListCandidatesInput.class,
                                        new StepAnnotations(
                                                "candidates",
                                                "CandidateProfiles",
                                                "Read one page of candidates from Harvest."),
                                        operation,
                                        new ConnectionRef("greenhouse", "greenhouse"),
                                        input -> input)
                                .branch("listed", ReturnCandidateProfilesPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGreenhouseListCandidates";
    }

    @Override
    public StepList<ListCandidatesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:candidates group-label:"CandidateProfiles"
    // dex:explanation text:"Return the selected candidate fields."
    public static final class ReturnCandidateProfilesPage implements Step<ListCandidatesResult> {
        @Override
        public Class<ListCandidatesResult> getInputType() {
            return ListCandidatesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListCandidatesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
