// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.contentful.ContentfulSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a published content type. */
public final class GetContentTypeFlow implements Flow<GetContentTypeInput> {
    private final QueryStep<
                    GetContentTypeInput,
                    GetContentTypeInput,
                    ContentfulReadOutput,
                    GetContentTypeResult>
            query;
    private final ReturnContentfulReadOutput complete = new ReturnContentfulReadOutput();

    /** Bind the Contentful query when the Worker registers this Flow. */
    public GetContentTypeFlow(Query<GetContentTypeInput, ContentfulReadOutput> operation) {
        query =
                new QueryStep<
                        GetContentTypeInput,
                        GetContentTypeInput,
                        ContentfulReadOutput,
                        GetContentTypeResult>(
                        ContentfulSteps.newGetContentTypeStep(
                                        "GetContentType",
                                        GetContentTypeInput.class,
                                        new StepAnnotations(
                                                "contentful",
                                                "Contentful",
                                                "Read a published content type."),
                                        operation,
                                        new ConnectionRef("contentful", "contentful"),
                                        input -> input)
                                .branch("found", ReturnContentfulReadOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaContentfulGetContentType";
    }

    @Override
    public StepList<GetContentTypeInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:contentful group-label:"Contentful"
    // dex:explanation text:"Return the getContentType result."
    public static final class ReturnContentfulReadOutput implements Step<GetContentTypeResult> {
        @Override
        public Class<GetContentTypeResult> getInputType() {
            return GetContentTypeResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetContentTypeResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
