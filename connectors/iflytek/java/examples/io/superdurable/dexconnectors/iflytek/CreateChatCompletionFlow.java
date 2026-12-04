// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.iflytek;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.iflytek.SparkChat.CreateChatCompletionResult;
import io.superdurable.dexconnectors.sdk.*;

/** Generate a Spark chat completion once using the named project connection. */
public final class CreateChatCompletionFlow implements Flow<CreateChatCompletionFlow.Request> {
    /** Supply one user prompt to the configured Spark model. */
    public static final class Request {
        /** Nonblank text, up to 2,000 Unicode characters. */
        public String prompt;
    }

    private final QueryStep<
                    Request, CreateChatCompletionInput, ChatCompletion, CreateChatCompletionResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public CreateChatCompletionFlow(Query<CreateChatCompletionInput, ChatCompletion> operation) {
        read =
                new QueryStep<
                        Request,
                        CreateChatCompletionInput,
                        ChatCompletion,
                        CreateChatCompletionResult>(
                        SparkChat.newCreateChatCompletionStep(
                                        "CreateChatCompletion",
                                        Request.class,
                                        new StepAnnotations(
                                                "iflytek",
                                                "Spark",
                                                "Generate a Spark chat completion."),
                                        operation,
                                        new ConnectionRef("iflytek", "iflytek"),
                                        input -> new CreateChatCompletionInput(input.prompt))
                                .branch("completed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSparkCreateChatCompletion";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:iflytek group-label:"Spark"
    // dex:explanation text:"Return the Spark createChatCompletion result."
    public static final class ReturnResult implements Step<CreateChatCompletionResult> {
        @Override
        public Class<CreateChatCompletionResult> getInputType() {
            return CreateChatCompletionResult.class;
        }

        @Override
        public StepDecision execute(Context context, CreateChatCompletionResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
