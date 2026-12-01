// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.amazonlambda.LambdaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete the named Lambda function. */
public final class DeleteFunctionFlow implements Flow<DeleteFunctionFlow.DeleteFunctionRequest> {
    /** Delete the named Lambda function. */
    public static final class DeleteFunctionRequest {
        /** Lambda functionName for this request. */
        public String functionName;
    }

    private final MutationStep<
                    DeleteFunctionRequest,
                    DeleteFunctionInput,
                    FunctionWriteResult,
                    DeleteFunctionResult>
            deletion;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the Lambda deletion when the Worker registers this Flow. */
    public DeleteFunctionFlow(Mutation<DeleteFunctionInput, FunctionWriteResult> operation) {
        deletion =
                new MutationStep<
                        DeleteFunctionRequest,
                        DeleteFunctionInput,
                        FunctionWriteResult,
                        DeleteFunctionResult>(
                        LambdaSteps.newDeleteFunctionStep(
                                        "DeleteFunction",
                                        DeleteFunctionRequest.class,
                                        new StepAnnotations(
                                                "amazon-lambda",
                                                "Lambda",
                                                "Delete the named Lambda function."),
                                        operation,
                                        new ConnectionRef("amazon-lambda", "amazon-lambda"),
                                        input -> new DeleteFunctionInput(input.functionName))
                                .branch("deleted", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaLambdaDeleteFunction";
    }

    @Override
    public StepList<DeleteFunctionRequest> getSteps() {
        return StepList.startStep(deletion).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:amazon-lambda group-label:"Lambda"
    // dex:explanation text:"Return the selected Lambda result."
    public static final class ReturnResult implements Step<DeleteFunctionResult> {
        @Override
        public Class<DeleteFunctionResult> getInputType() {
            return DeleteFunctionResult.class;
        }

        @Override
        public StepDecision execute(Context context, DeleteFunctionResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
