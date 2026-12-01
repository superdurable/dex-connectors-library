// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.amazonlambda.LambdaSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of Lambda functions. */
public final class ListFunctionsFlow implements Flow<ListFunctionsFlow.ListFunctionsRequest> {
    /** List one page of Lambda functions. */
    public static final class ListFunctionsRequest {
        /** Lambda marker for this request. */
        public String marker;

        /** Maximum functions on the page. */
        public int maxItems;
    }

    private final QueryStep<
                    ListFunctionsRequest, ListFunctionsInput, FunctionPage, ListFunctionsResult>
            query;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the Lambda query when the Worker registers this Flow. */
    public ListFunctionsFlow(Query<ListFunctionsInput, FunctionPage> operation) {
        query =
                new QueryStep<
                        ListFunctionsRequest,
                        ListFunctionsInput,
                        FunctionPage,
                        ListFunctionsResult>(
                        LambdaSteps.newListFunctionsStep(
                                        "ListFunctions",
                                        ListFunctionsRequest.class,
                                        new StepAnnotations(
                                                "amazon-lambda",
                                                "Lambda",
                                                "List one page of Lambda functions."),
                                        operation,
                                        new ConnectionRef("amazon-lambda", "amazon-lambda"),
                                        input ->
                                                new ListFunctionsInput(
                                                        input.marker, input.maxItems))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaLambdaListFunctions";
    }

    @Override
    public StepList<ListFunctionsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:amazon-lambda group-label:"Lambda"
    // dex:explanation text:"Return the selected Lambda result."
    public static final class ReturnResult implements Step<ListFunctionsResult> {
        @Override
        public Class<ListFunctionsResult> getInputType() {
            return ListFunctionsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListFunctionsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
