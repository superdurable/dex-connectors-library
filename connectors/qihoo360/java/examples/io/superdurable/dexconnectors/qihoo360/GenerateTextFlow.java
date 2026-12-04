// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qihoo360;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.qihoo360.GenerateTextFlow.TextGenerationRequest;
import io.superdurable.dexconnectors.qihoo360.TextGenerationSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Generate a bounded text response from Qihoo360. */
public final class GenerateTextFlow implements Flow<TextGenerationRequest> {
    /** Form input for this Qihoo360 Flow. */
    public static final class TextGenerationRequest {
        /** One user message. */
        public String prompt;

        /** Maximum output tokens; zero selects 1024. */
        public long maxOutputTokens;

        /** Restore a start request. */
        public TextGenerationRequest() {}

        /** Select the prompt and output budget. */
        public TextGenerationRequest(String prompt, long maxOutputTokens) {
            this.prompt = prompt;
            this.maxOutputTokens = maxOutputTokens;
        }
    }

    private final QueryStep<
                    TextGenerationRequest,
                    GenerateTextInput,
                    GenerateTextOutput,
                    GenerateTextResult>
            query;
    private final ReturnGenerateTextOutput complete = new ReturnGenerateTextOutput();

    /** Bind the Qihoo360 query when the Worker registers this Flow. */
    public GenerateTextFlow(Query<GenerateTextInput, GenerateTextOutput> operation) {
        query =
                new QueryStep<
                        TextGenerationRequest,
                        GenerateTextInput,
                        GenerateTextOutput,
                        GenerateTextResult>(
                        TextGenerationSteps.newGenerateTextStep(
                                        "GenerateText",
                                        TextGenerationRequest.class,
                                        new StepAnnotations(
                                                "generation",
                                                "Qihoo360 text generation",
                                                "Generate a bounded text response from Qihoo360."),
                                        operation,
                                        new ConnectionRef("qihoo360", "qihoo360"),
                                        input ->
                                                new GenerateTextInput(
                                                        input.prompt, input.maxOutputTokens))
                                .branch("generated", ReturnGenerateTextOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaQihoo360GenerateText";
    }

    @Override
    public StepList<TextGenerationRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:generation group-label:"Qihoo360 text generation"
    // dex:explanation text:"Return the Qihoo360 result."
    public static final class ReturnGenerateTextOutput implements Step<GenerateTextResult> {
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
