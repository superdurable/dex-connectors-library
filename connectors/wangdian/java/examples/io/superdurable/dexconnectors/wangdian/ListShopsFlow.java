// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wangdian;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.wangdian.ListShopsFlow.ListShopsRequest;
import io.superdurable.dexconnectors.wangdian.ShopSteps.*;

/** List one page of enabled shops. */
public final class ListShopsFlow implements Flow<ListShopsRequest> {
    /** Form input for this Wangdian Flow. */
    public static final class ListShopsRequest {
        /** Zero-based page number, at most one million. */
        public long page;

        /** Requested shop count, 1–100. Zero selects 30. */
        public long pageSize;

        /** Construct the input for Dex Web. */
        public ListShopsRequest() {}

        /** Select one shop page. */
        public ListShopsRequest(long page, long pageSize) {
            this.page = page;
            this.pageSize = pageSize;
        }
    }

    private final QueryStep<ListShopsRequest, ListShopsInput, ListShopsOutput, ListShopsResult>
            query;
    private final ReturnListShopsOutput complete = new ReturnListShopsOutput();

    /** Bind the Wangdian query when the Worker registers this Flow. */
    public ListShopsFlow(Query<ListShopsInput, ListShopsOutput> operation) {
        query =
                new QueryStep<ListShopsRequest, ListShopsInput, ListShopsOutput, ListShopsResult>(
                        ShopSteps.newListShopsStep(
                                        "ListShops",
                                        ListShopsRequest.class,
                                        new StepAnnotations(
                                                "wangdian", "Wangdian", "Read one shop page."),
                                        operation,
                                        new ConnectionRef("wangdian", "wangdian"),
                                        input -> new ListShopsInput(input.page, input.pageSize))
                                .branch("listed", ReturnListShopsOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaWangdianListShops";
    }

    @Override
    public StepList<ListShopsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:wangdian group-label:"Wangdian"
    // dex:explanation text:"Return the Wangdian result."
    public static final class ReturnListShopsOutput implements Step<ListShopsResult> {
        @Override
        public Class<ListShopsResult> getInputType() {
            return ListShopsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListShopsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
