// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.harvest.HarvestSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one page of estimates. */
public final class ListEstimatesFlow implements Flow<ListEstimatesInput> {
    private final QueryStep<
                    ListEstimatesInput, ListEstimatesInput, EstimatePage, ListEstimatesResult>
            query;
    private final ReturnEstimatePage complete = new ReturnEstimatePage();

    /** Bind the Harvest query when the Worker registers this Flow. */
    public ListEstimatesFlow(Query<ListEstimatesInput, EstimatePage> operation) {
        query =
                new QueryStep<
                        ListEstimatesInput, ListEstimatesInput, EstimatePage, ListEstimatesResult>(
                        HarvestSteps.newListEstimatesStep(
                                        "ListEstimates",
                                        ListEstimatesInput.class,
                                        new StepAnnotations(
                                                "records",
                                                "Records",
                                                "Read one page of estimates."),
                                        operation,
                                        new ConnectionRef("harvest", "harvest"),
                                        input -> input)
                                .branch("listed", ReturnEstimatePage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaHarvestListEstimates";
    }

    @Override
    public StepList<ListEstimatesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:records group-label:"Records"
    // dex:explanation text:"Return the page of estimates."
    public static final class ReturnEstimatePage implements Step<ListEstimatesResult> {
        @Override
        public Class<ListEstimatesResult> getInputType() {
            return ListEstimatesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListEstimatesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
