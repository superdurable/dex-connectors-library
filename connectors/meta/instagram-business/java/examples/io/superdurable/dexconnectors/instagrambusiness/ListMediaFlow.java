// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.instagrambusiness;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.instagrambusiness.InstagramSteps.*;
import io.superdurable.dexconnectors.instagrambusiness.ListMediaFlow.ListMediaRequest;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of media for a professional account. */
public final class ListMediaFlow implements Flow<ListMediaRequest> {
    /** Form input for this InstagramBusiness Flow. */
    public static final class ListMediaRequest {
        /** Numeric Instagram identifier. */
        public String igUserId;

        /** Cursor returned by the preceding page. Empty selects the first page. */
        public String after = "";

        /** Create a request for Dex Web. */
        public ListMediaRequest() {}

        /** Select the Instagram resource to read. */
        public ListMediaRequest(String igUserId, String after) {
            this.igUserId = igUserId;
            this.after = after;
        }
    }

    private final QueryStep<ListMediaRequest, ListMediaInput, MediaListPage, ListMediaResult> query;
    private final ReturnMediaListPage complete = new ReturnMediaListPage();

    /** Bind the InstagramBusiness query when the Worker registers this Flow. */
    public ListMediaFlow(Query<ListMediaInput, MediaListPage> operation) {
        query =
                new QueryStep<ListMediaRequest, ListMediaInput, MediaListPage, ListMediaResult>(
                        InstagramSteps.newListMediaStep(
                                        "ListMedia",
                                        ListMediaRequest.class,
                                        new StepAnnotations(
                                                "instagram",
                                                "Instagram Business",
                                                "List one page of media for a professional"
                                                    + " account."),
                                        operation,
                                        new ConnectionRef(
                                                "instagram-business", "instagram-business"),
                                        input -> new ListMediaInput(input.igUserId, input.after))
                                .branch("listed", ReturnMediaListPage.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaInstagramBusinessListMedia";
    }

    @Override
    public StepList<ListMediaRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:instagram group-label:"Instagram Business"
    // dex:explanation text:"Return the InstagramBusiness result."
    public static final class ReturnMediaListPage implements Step<ListMediaResult> {
        @Override
        public Class<ListMediaResult> getInputType() {
            return ListMediaResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListMediaResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
