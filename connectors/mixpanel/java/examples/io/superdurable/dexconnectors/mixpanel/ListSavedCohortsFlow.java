// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.mixpanel.MixpanelSteps.ListSavedCohortsResult;
import io.superdurable.dexconnectors.sdk.*;

/** Return a bounded list of saved cohort metadata. */
public final class ListSavedCohortsFlow implements Flow<ListSavedCohortsFlow.Request> {
    /** Safe input for the ListSavedCohorts example. */
    public static final class Request {
        /** Maximum number of cohorts, from 1 through 1000. */
        public int limit;
    }

    private final QueryStep<Request, ListSavedCohortsInput, SavedCohorts, ListSavedCohortsResult>
            providerStep;
    private final Complete complete = new Complete();

    /** Bind the provider operation to the static mixpanel connection. */
    public ListSavedCohortsFlow(Query<ListSavedCohortsInput, SavedCohorts> operation) {
        providerStep =
                new QueryStep<Request, ListSavedCohortsInput, SavedCohorts, ListSavedCohortsResult>(
                        MixpanelSteps.newListSavedCohortsStep(
                                        "ListSavedCohortsInMixpanel",
                                        Request.class,
                                        new StepAnnotations(
                                                "mixpanel",
                                                "Mixpanel",
                                                "Return a bounded list of saved cohort metadata."),
                                        operation,
                                        new ConnectionRef("mixpanel", "mixpanel"),
                                        request -> new ListSavedCohortsInput(request.limit))
                                .branch("listed", Complete.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaMixpanelListSavedCohorts";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(providerStep).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:mixpanel group-label:"Mixpanel"
    // dex:explanation text:"Complete with the Mixpanel operation result."
    public static final class Complete implements Step<ListSavedCohortsResult> {
        @Override
        public Class<ListSavedCohortsResult> getInputType() {
            return ListSavedCohortsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListSavedCohortsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
