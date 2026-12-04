// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fastgpt;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.fastgpt.DatasetDetailsSteps.*;
import io.superdurable.dexconnectors.fastgpt.GetDatasetDetailsFlow.DatasetDetailsRequest;
import io.superdurable.dexconnectors.sdk.*;

/** Read metadata for a FastGPT knowledge base. */
public final class GetDatasetDetailsFlow implements Flow<DatasetDetailsRequest> {
    /** Form input for this FastGPT Flow. */
    public static final class DatasetDetailsRequest {
        /** Knowledge base ID copied from its FastGPT URL. */
        public String id;

        /** Create a request for Dex Web. */
        public DatasetDetailsRequest() {}

        /** Select a knowledge base by ID. */
        public DatasetDetailsRequest(String id) {
            this.id = id;
        }
    }

    private final QueryStep<
                    DatasetDetailsRequest,
                    GetDatasetDetailsInput,
                    GetDatasetDetailsOutput,
                    GetDatasetDetailsResult>
            query;
    private final ReturnGetDatasetDetailsOutput complete = new ReturnGetDatasetDetailsOutput();

    /** Bind the FastGPT query when the Worker registers this Flow. */
    public GetDatasetDetailsFlow(Query<GetDatasetDetailsInput, GetDatasetDetailsOutput> operation) {
        query =
                new QueryStep<
                        DatasetDetailsRequest,
                        GetDatasetDetailsInput,
                        GetDatasetDetailsOutput,
                        GetDatasetDetailsResult>(
                        DatasetDetailsSteps.newGetDatasetDetailsStep(
                                        "GetDatasetDetails",
                                        DatasetDetailsRequest.class,
                                        new StepAnnotations(
                                                "get-dataset-details",
                                                "FastGPT knowledge base metadata",
                                                "Read metadata for a FastGPT knowledge base."),
                                        operation,
                                        new ConnectionRef("fastgpt", "fastgpt"),
                                        input -> new GetDatasetDetailsInput(input.id))
                                .branch("found", ReturnGetDatasetDetailsOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaFastGPTGetDatasetDetails";
    }

    @Override
    public StepList<DatasetDetailsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-dataset-details group-label:"FastGPT knowledge base metadata"
    // dex:explanation text:"Return the FastGPT result."
    public static final class ReturnGetDatasetDetailsOutput
            implements Step<GetDatasetDetailsResult> {
        @Override
        public Class<GetDatasetDetailsResult> getInputType() {
            return GetDatasetDetailsResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetDatasetDetailsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
