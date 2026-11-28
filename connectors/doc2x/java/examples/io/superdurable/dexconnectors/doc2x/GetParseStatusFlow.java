// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.doc2x;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.doc2x.GetParseStatusFlow.ParseStatusRequest;
import io.superdurable.dexconnectors.doc2x.ParseStatusSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the status of an existing PDF parsing task. */
public final class GetParseStatusFlow implements Flow<ParseStatusRequest> {
    /** Form input for this Doc2X Flow. */
    public static final class ParseStatusRequest {
        /** Opaque uid returned by PDF preupload. */
        public String uid;

        /** Create a request for Dex Web. */
        public ParseStatusRequest() {}

        /** Select the task status to read. */
        public ParseStatusRequest(String uid) {
            this.uid = uid;
        }
    }

    private final QueryStep<
                    ParseStatusRequest,
                    GetParseStatusInput,
                    GetParseStatusOutput,
                    GetParseStatusResult>
            query;
    private final ReturnGetParseStatusOutput complete = new ReturnGetParseStatusOutput();

    /** Bind the Doc2X query when the Worker registers this Flow. */
    public GetParseStatusFlow(Query<GetParseStatusInput, GetParseStatusOutput> operation) {
        query =
                new QueryStep<
                        ParseStatusRequest,
                        GetParseStatusInput,
                        GetParseStatusOutput,
                        GetParseStatusResult>(
                        ParseStatusSteps.newGetParseStatusStep(
                                        "GetParseStatus",
                                        ParseStatusRequest.class,
                                        new StepAnnotations(
                                                "tasks",
                                                "Doc2X task status",
                                                "Read the status of an existing PDF parsing task."),
                                        operation,
                                        new ConnectionRef("doc2x", "doc2x"),
                                        input -> new GetParseStatusInput(input.uid))
                                .branch("found", ReturnGetParseStatusOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaDoc2XGetParseStatus";
    }

    @Override
    public StepList<ParseStatusRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:tasks group-label:"Doc2X task status"
    // dex:explanation text:"Return the Doc2X result."
    public static final class ReturnGetParseStatusOutput implements Step<GetParseStatusResult> {
        @Override
        public Class<GetParseStatusResult> getInputType() {
            return GetParseStatusResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetParseStatusResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
