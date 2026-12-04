// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pinterest.ListPinsFlow.Request;
import io.superdurable.dexconnectors.pinterest.PinterestSteps.ListPinsResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read Pinterest listPins once using the named project connection. */
public final class ListPinsFlow implements Flow<Request> {
    /** Input for this Pinterest query. */
    public static final class Request {
        /** Maximum entries from 1 to 250. Zero selects 25. */
        public long pageSize;

        /** Opaque cursor from the previous page. Blank starts the first page. */
        public String bookmark;
    }

    private final QueryStep<Request, ListPinsInput, PinsPage, ListPinsResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListPinsFlow(Query<ListPinsInput, PinsPage> operation) {
        read =
                new QueryStep<Request, ListPinsInput, PinsPage, ListPinsResult>(
                        PinterestSteps.newListPinsStep(
                                        "ListPins",
                                        Request.class,
                                        new StepAnnotations(
                                                "pinterest",
                                                "Pinterest",
                                                "Read Pinterest listPins."),
                                        operation,
                                        new ConnectionRef("pinterest", "pinterest"),
                                        input -> new ListPinsInput(input.pageSize, input.bookmark))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPinterestListPins";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:pinterest group-label:"Pinterest"
    // dex:explanation text:"Return the Pinterest listPins result."
    public static final class ReturnResult implements Step<ListPinsResult> {
        @Override
        public Class<ListPinsResult> getInputType() {
            return ListPinsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListPinsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
