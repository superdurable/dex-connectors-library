// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.cohere.CohereSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Rank the documents by relevance to the query. */
public final class RerankFlow implements Flow<RerankInput> {
    private final QueryStep<RerankInput, RerankInput, RerankOutput, RerankResult> query;
    private final ReturnRerankOutput complete = new ReturnRerankOutput();

    /** Bind the Cohere query when the Worker registers this Flow. */
    public RerankFlow(Query<RerankInput, RerankOutput> operation) {
        query =
                new QueryStep<RerankInput, RerankInput, RerankOutput, RerankResult>(
                        CohereSteps.newRerankStep(
                                        "Rerank",
                                        RerankInput.class,
                                        new StepAnnotations(
                                                "cohere",
                                                "Cohere",
                                                "Rank the documents by relevance to the query."),
                                        operation,
                                        new ConnectionRef("cohere", "cohere"),
                                        input -> input)
                                .branch("ranked", ReturnRerankOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCohereRerank";
    }

    @Override
    public StepList<RerankInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:cohere group-label:"Cohere"
    // dex:explanation text:"Return the rerank result."
    public static final class ReturnRerankOutput implements Step<RerankResult> {
        @Override
        public Class<RerankResult> getInputType() {
            return RerankResult.class;
        }

        @Override
        public StepDecision execute(Context context, RerankResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
