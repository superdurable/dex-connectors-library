// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.contentful.ContentfulSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read a published asset. */
public final class GetAssetFlow implements Flow<GetAssetInput> {
    private final QueryStep<GetAssetInput, GetAssetInput, ContentfulReadOutput, GetAssetResult>
            query;
    private final ReturnContentfulReadOutput complete = new ReturnContentfulReadOutput();

    /** Bind the Contentful query when the Worker registers this Flow. */
    public GetAssetFlow(Query<GetAssetInput, ContentfulReadOutput> operation) {
        query =
                new QueryStep<GetAssetInput, GetAssetInput, ContentfulReadOutput, GetAssetResult>(
                        ContentfulSteps.newGetAssetStep(
                                        "GetAsset",
                                        GetAssetInput.class,
                                        new StepAnnotations(
                                                "contentful",
                                                "Contentful",
                                                "Read a published asset."),
                                        operation,
                                        new ConnectionRef("contentful", "contentful"),
                                        input -> input)
                                .branch("found", ReturnContentfulReadOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaContentfulGetAsset";
    }

    @Override
    public StepList<GetAssetInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:contentful group-label:"Contentful"
    // dex:explanation text:"Return the getAsset result."
    public static final class ReturnContentfulReadOutput implements Step<GetAssetResult> {
        @Override
        public Class<GetAssetResult> getInputType() {
            return GetAssetResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetAssetResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
