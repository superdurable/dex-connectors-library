// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.douyin;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.douyin.BehaviorSummarySteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read aggregate mini app activity for one completed reporting day. */
public final class GetBehaviorSummaryFlow implements Flow<GetBehaviorSummaryInput> {
    private final QueryStep<
                    GetBehaviorSummaryInput,
                    GetBehaviorSummaryInput,
                    GetBehaviorSummaryOutput,
                    GetBehaviorSummaryResult>
            query;
    private final ReturnGetBehaviorSummaryOutput complete = new ReturnGetBehaviorSummaryOutput();

    /** Bind the Douyin query when the Worker registers this Flow. */
    public GetBehaviorSummaryFlow(
            Query<GetBehaviorSummaryInput, GetBehaviorSummaryOutput> operation) {
        query =
                new QueryStep<
                        GetBehaviorSummaryInput,
                        GetBehaviorSummaryInput,
                        GetBehaviorSummaryOutput,
                        GetBehaviorSummaryResult>(
                        BehaviorSummarySteps.newGetBehaviorSummaryStep(
                                        "GetBehaviorSummary",
                                        GetBehaviorSummaryInput.class,
                                        new StepAnnotations(
                                                "douyin",
                                                "Douyin",
                                                "Read aggregate mini app activity for one completed"
                                                    + " reporting day."),
                                        operation,
                                        new ConnectionRef("douyin", "douyin"),
                                        input -> input)
                                .branch("found", ReturnGetBehaviorSummaryOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaDouyinGetBehaviorSummary";
    }

    @Override
    public StepList<GetBehaviorSummaryInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:douyin group-label:"Douyin"
    // dex:explanation text:"Return the getBehaviorSummary result."
    public static final class ReturnGetBehaviorSummaryOutput
            implements Step<GetBehaviorSummaryResult> {
        @Override
        public Class<GetBehaviorSummaryResult> getInputType() {
            return GetBehaviorSummaryResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetBehaviorSummaryResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
