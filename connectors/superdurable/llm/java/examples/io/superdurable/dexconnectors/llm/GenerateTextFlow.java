// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.llm.LlmSteps.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.textgen.*;

/** Generate text with the configured provider. */
public final class GenerateTextFlow implements Flow<TextGenerationRequest> {
    private final QueryStep<
                    TextGenerationRequest,
                    TextGenerationRequest,
                    TextGenerationResponse,
                    GenerateTextResult>
            query;
    private final ReturnGeneration complete = new ReturnGeneration();

    /** Bind the LLM query when the Worker registers this Flow. */
    public GenerateTextFlow(Query<TextGenerationRequest, TextGenerationResponse> operation) {
        query =
                new QueryStep<
                        TextGenerationRequest,
                        TextGenerationRequest,
                        TextGenerationResponse,
                        GenerateTextResult>(
                        LlmSteps.newGenerateTextStep(
                                        "GenerateText",
                                        TextGenerationRequest.class,
                                        new StepAnnotations(
                                                "llm",
                                                "LLM",
                                                "Generate text with the configured provider."),
                                        operation,
                                        new ConnectionRef("llm", "llm"),
                                        input -> input)
                                .branch("generated", ReturnGeneration.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaGenerateText";
    }

    @Override
    public StepList<TextGenerationRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:llm group-label:"LLM"
    // dex:explanation text:"Return the generated text and usage."
    public static final class ReturnGeneration implements Step<GenerateTextResult> {
        @Override
        public Class<GenerateTextResult> getInputType() {
            return GenerateTextResult.class;
        }

        @Override
        public StepDecision execute(Context context, GenerateTextResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
