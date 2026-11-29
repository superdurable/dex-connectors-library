// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.cohere.CohereSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Embed the input texts as ordered vectors. */
public final class EmbedFlow implements Flow<EmbedInput> {
    private final QueryStep<EmbedInput, EmbedInput, EmbedOutput, EmbedResult> query;
    private final ReturnEmbedOutput complete = new ReturnEmbedOutput();

    /** Bind the Cohere query when the Worker registers this Flow. */
    public EmbedFlow(Query<EmbedInput, EmbedOutput> operation) {
        query =
                new QueryStep<EmbedInput, EmbedInput, EmbedOutput, EmbedResult>(
                        CohereSteps.newEmbedStep(
                                        "Embed",
                                        EmbedInput.class,
                                        new StepAnnotations(
                                                "cohere",
                                                "Cohere",
                                                "Embed the input texts as ordered vectors."),
                                        operation,
                                        new ConnectionRef("cohere", "cohere"),
                                        input -> input)
                                .branch("embedded", ReturnEmbedOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaCohereEmbed";
    }

    @Override
    public StepList<EmbedInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:cohere group-label:"Cohere"
    // dex:explanation text:"Return the embed result."
    public static final class ReturnEmbedOutput implements Step<EmbedResult> {
        @Override
        public Class<EmbedResult> getInputType() {
            return EmbedResult.class;
        }

        @Override
        public StepDecision execute(Context context, EmbedResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
