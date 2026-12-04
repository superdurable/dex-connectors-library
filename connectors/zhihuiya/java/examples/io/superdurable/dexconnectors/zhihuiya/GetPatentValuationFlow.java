// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zhihuiya;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.zhihuiya.ZhihuiyaSteps.*;

/** Read the patent valuation. */
public final class GetPatentValuationFlow implements Flow<GetPatentValuationInput> {
    private final QueryStep<
                    GetPatentValuationInput,
                    GetPatentValuationInput,
                    GetPatentValuationOutput,
                    GetPatentValuationResult>
            query;
    private final ReturnValuation complete = new ReturnValuation();

    /** Bind the Zhihuiya query when the Worker registers this Flow. */
    public GetPatentValuationFlow(
            Query<GetPatentValuationInput, GetPatentValuationOutput> operation) {
        query =
                new QueryStep<
                        GetPatentValuationInput,
                        GetPatentValuationInput,
                        GetPatentValuationOutput,
                        GetPatentValuationResult>(
                        ZhihuiyaSteps.newGetPatentValuationStep(
                                        "GetPatentValuation",
                                        GetPatentValuationInput.class,
                                        new StepAnnotations(
                                                "valuations",
                                                "Valuations",
                                                "Read the patent valuation."),
                                        operation,
                                        new ConnectionRef("zhihuiya", "zhihuiya"),
                                        input -> input)
                                .branch("found", ReturnValuation.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaZhihuiyaGetPatentValuation";
    }

    @Override
    public StepList<GetPatentValuationInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:valuations group-label:"Valuations"
    // dex:explanation text:"Return the patent valuation."
    public static final class ReturnValuation implements Step<GetPatentValuationResult> {
        @Override
        public Class<GetPatentValuationResult> getInputType() {
            return GetPatentValuationResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetPatentValuationResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
