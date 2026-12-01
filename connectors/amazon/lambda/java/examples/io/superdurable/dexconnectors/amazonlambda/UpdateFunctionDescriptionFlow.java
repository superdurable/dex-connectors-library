// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.amazonlambda.LambdaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace the named function description. */
public final class UpdateFunctionDescriptionFlow
        implements Flow<UpdateFunctionDescriptionFlow.UpdateFunctionDescriptionRequest> {
    /** Replace the named function description. */
    public static final class UpdateFunctionDescriptionRequest {
        /** Lambda functionName for this request. */
        public String functionName;

        /** Replacement description. */
        public String description;
    }

    private final MutationStep<
                    UpdateFunctionDescriptionRequest,
                    UpdateFunctionDescriptionInput,
                    FunctionDetails,
                    UpdateFunctionDescriptionResult>
            mutation;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the Lambda mutation when the Worker registers this Flow. */
    public UpdateFunctionDescriptionFlow(
            Mutation<UpdateFunctionDescriptionInput, FunctionDetails> operation) {
        mutation =
                new MutationStep<
                        UpdateFunctionDescriptionRequest,
                        UpdateFunctionDescriptionInput,
                        FunctionDetails,
                        UpdateFunctionDescriptionResult>(
                        LambdaSteps.newUpdateFunctionDescriptionStep(
                                        "UpdateFunctionDescription",
                                        UpdateFunctionDescriptionRequest.class,
                                        new StepAnnotations(
                                                "amazon-lambda",
                                                "Lambda",
                                                "Replace the named function description."),
                                        operation,
                                        new ConnectionRef("amazon-lambda", "amazon-lambda"),
                                        input ->
                                                new UpdateFunctionDescriptionInput(
                                                        input.functionName, input.description))
                                .branch("updated", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaLambdaUpdateFunctionDescription";
    }

    @Override
    public StepList<UpdateFunctionDescriptionRequest> getSteps() {
        return StepList.startStep(mutation).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:amazon-lambda group-label:"Lambda"
    // dex:explanation text:"Return the selected Lambda result."
    public static final class ReturnResult implements Step<UpdateFunctionDescriptionResult> {
        @Override
        public Class<UpdateFunctionDescriptionResult> getInputType() {
            return UpdateFunctionDescriptionResult.class;
        }

        @Override
        public StepDecision execute(Context context, UpdateFunctionDescriptionResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
