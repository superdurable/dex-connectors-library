// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.instagrambusiness;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.instagrambusiness.GetMediaFlow.GetMediaRequest;
import io.superdurable.dexconnectors.instagrambusiness.InstagramSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read public metadata for one media object. */
public final class GetMediaFlow implements Flow<GetMediaRequest> {
    /** Form input for this InstagramBusiness Flow. */
    public static final class GetMediaRequest {
        /** Numeric Instagram identifier. */
        public String mediaId;

        /** Create a request for Dex Web. */
        public GetMediaRequest() {}

        /** Select the Instagram resource to read. */
        public GetMediaRequest(String mediaId) {
            this.mediaId = mediaId;
        }
    }

    private final QueryStep<GetMediaRequest, GetMediaInput, InstagramMedia, GetMediaResult> query;
    private final ReturnInstagramMedia complete = new ReturnInstagramMedia();

    /** Bind the InstagramBusiness query when the Worker registers this Flow. */
    public GetMediaFlow(Query<GetMediaInput, InstagramMedia> operation) {
        query =
                new QueryStep<GetMediaRequest, GetMediaInput, InstagramMedia, GetMediaResult>(
                        InstagramSteps.newGetMediaStep(
                                        "GetMedia",
                                        GetMediaRequest.class,
                                        new StepAnnotations(
                                                "instagram",
                                                "Instagram Business",
                                                "Read public metadata for one media object."),
                                        operation,
                                        new ConnectionRef(
                                                "instagram-business", "instagram-business"),
                                        input -> new GetMediaInput(input.mediaId))
                                .branch("found", ReturnInstagramMedia.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaInstagramBusinessGetMedia";
    }

    @Override
    public StepList<GetMediaRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:instagram group-label:"Instagram Business"
    // dex:explanation text:"Return the InstagramBusiness result."
    public static final class ReturnInstagramMedia implements Step<GetMediaResult> {
        @Override
        public Class<GetMediaResult> getInputType() {
            return GetMediaResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetMediaResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
