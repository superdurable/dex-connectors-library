// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shixiseng;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.shixiseng.ShixisengSteps.*;

/** Read the industry labels. */
public final class ListIndustriesFlow implements Flow<ListIndustriesInput> {
    private final QueryStep<
                    ListIndustriesInput,
                    ListIndustriesInput,
                    ListIndustriesOutput,
                    ListIndustriesResult>
            query;
    private final ReturnIndustries complete = new ReturnIndustries();

    /** Bind the Shixiseng query when the Worker registers this Flow. */
    public ListIndustriesFlow(Query<ListIndustriesInput, ListIndustriesOutput> operation) {
        query =
                new QueryStep<
                        ListIndustriesInput,
                        ListIndustriesInput,
                        ListIndustriesOutput,
                        ListIndustriesResult>(
                        ShixisengSteps.newListIndustriesStep(
                                        "ListIndustries",
                                        ListIndustriesInput.class,
                                        new StepAnnotations(
                                                "industries",
                                                "Industries",
                                                "Read the industry labels."),
                                        operation,
                                        new ConnectionRef("shixiseng", "shixiseng"),
                                        input -> input)
                                .branch("found", ReturnIndustries.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaShixisengListIndustries";
    }

    @Override
    public StepList<ListIndustriesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:industries group-label:"Industries"
    // dex:explanation text:"Return the industry labels."
    public static final class ReturnIndustries implements Step<ListIndustriesResult> {
        @Override
        public Class<ListIndustriesResult> getInputType() {
            return ListIndustriesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListIndustriesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
