// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.contentful.ContentfulSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the space metadata. */
public final class GetSpaceFlow implements Flow<GetSpaceInput> {
    private final QueryStep<GetSpaceInput, GetSpaceInput, ContentfulReadOutput, GetSpaceResult>
            query;
    private final ReturnContentfulReadOutput complete = new ReturnContentfulReadOutput();

    /** Bind the Contentful query when the Worker registers this Flow. */
    public GetSpaceFlow(Query<GetSpaceInput, ContentfulReadOutput> operation) {
        query =
                new QueryStep<GetSpaceInput, GetSpaceInput, ContentfulReadOutput, GetSpaceResult>(
                        ContentfulSteps.newGetSpaceStep(
                                        "GetSpace",
                                        GetSpaceInput.class,
                                        new StepAnnotations(
                                                "contentful",
                                                "Contentful",
                                                "Read the space metadata."),
                                        operation,
                                        new ConnectionRef("contentful", "contentful"),
                                        input -> input)
                                .branch("found", ReturnContentfulReadOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaContentfulGetSpace";
    }

    @Override
    public StepList<GetSpaceInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:contentful group-label:"Contentful"
    // dex:explanation text:"Return the getSpace result."
    public static final class ReturnContentfulReadOutput implements Step<GetSpaceResult> {
        @Override
        public Class<GetSpaceResult> getInputType() {
            return GetSpaceResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetSpaceResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
