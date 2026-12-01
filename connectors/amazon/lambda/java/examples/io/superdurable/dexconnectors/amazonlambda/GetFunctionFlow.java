// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.amazonlambda.LambdaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the named Lambda function. */
public final class GetFunctionFlow implements Flow<GetFunctionFlow.GetFunctionRequest> {
    /** Read the named Lambda function. */
    public static final class GetFunctionRequest {
        /** Lambda functionName for this request. */
        public String functionName;
    }

    private final QueryStep<
                    GetFunctionRequest, GetFunctionInput, FunctionDetails, GetFunctionResult>
            query;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the Lambda query when the Worker registers this Flow. */
    public GetFunctionFlow(Query<GetFunctionInput, FunctionDetails> operation) {
        query =
                new QueryStep<
                        GetFunctionRequest, GetFunctionInput, FunctionDetails, GetFunctionResult>(
                        LambdaSteps.newGetFunctionStep(
                                        "GetFunction",
                                        GetFunctionRequest.class,
                                        new StepAnnotations(
                                                "amazon-lambda",
                                                "Lambda",
                                                "Read the named Lambda function."),
                                        operation,
                                        new ConnectionRef("amazon-lambda", "amazon-lambda"),
                                        input -> new GetFunctionInput(input.functionName))
                                .branch("found", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaLambdaGetFunction";
    }

    @Override
    public StepList<GetFunctionRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:amazon-lambda group-label:"Lambda"
    // dex:explanation text:"Return the selected Lambda result."
    public static final class ReturnResult implements Step<GetFunctionResult> {
        @Override
        public Class<GetFunctionResult> getInputType() {
            return GetFunctionResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetFunctionResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
