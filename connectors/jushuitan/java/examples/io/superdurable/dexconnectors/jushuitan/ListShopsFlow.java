// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jushuitan;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.jushuitan.ListShopsFlow.ListShopsRequest;
import io.superdurable.dexconnectors.jushuitan.ShopSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of enabled shops. */
public final class ListShopsFlow implements Flow<ListShopsRequest> {
    /** Form input for this Jushuitan Flow. */
    public static final class ListShopsRequest {
        /** One-based page index. */
        public long pageIndex;

        /** Requested shop count, 1–100. */
        public long pageSize;

        /** Construct the input for Dex Web. */
        public ListShopsRequest() {}

        /** Select one shop page. */
        public ListShopsRequest(long pageIndex, long pageSize) {
            this.pageIndex = pageIndex;
            this.pageSize = pageSize;
        }
    }

    private final QueryStep<ListShopsRequest, ListShopsInput, ListShopsOutput, ListShopsResult>
            query;
    private final ReturnListShopsOutput complete = new ReturnListShopsOutput();

    /** Bind the Jushuitan query when the Worker registers this Flow. */
    public ListShopsFlow(Query<ListShopsInput, ListShopsOutput> operation) {
        query =
                new QueryStep<ListShopsRequest, ListShopsInput, ListShopsOutput, ListShopsResult>(
                        ShopSteps.newListShopsStep(
                                        "ListShops",
                                        ListShopsRequest.class,
                                        new StepAnnotations(
                                                "jushuitan", "Jushuitan", "Read one shop page."),
                                        operation,
                                        new ConnectionRef("jushuitan", "jushuitan"),
                                        input ->
                                                new ListShopsInput(input.pageIndex, input.pageSize))
                                .branch("found", ReturnListShopsOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaJushuitanListShops";
    }

    @Override
    public StepList<ListShopsRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:jushuitan group-label:"Jushuitan"
    // dex:explanation text:"Return the Jushuitan result."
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
