// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pinterest.ListBoardPinsFlow.Request;
import io.superdurable.dexconnectors.pinterest.PinterestSteps.ListBoardPinsResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read Pinterest listBoardPins once using the named project connection. */
public final class ListBoardPinsFlow implements Flow<Request> {
    /** Input for this Pinterest query. */
    public static final class Request {
        /** Numeric identity of the containing board. */
        public String boardId;

        /** Maximum entries from 1 to 250. Zero selects 25. */
        public long pageSize;

        /** Opaque cursor from the previous page. Blank starts the first page. */
        public String bookmark;
    }

    private final QueryStep<Request, ListBoardPinsInput, PinsPage, ListBoardPinsResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListBoardPinsFlow(Query<ListBoardPinsInput, PinsPage> operation) {
        read =
                new QueryStep<Request, ListBoardPinsInput, PinsPage, ListBoardPinsResult>(
                        PinterestSteps.newListBoardPinsStep(
                                        "ListBoardPins",
                                        Request.class,
                                        new StepAnnotations(
                                                "pinterest",
                                                "Pinterest",
                                                "Read Pinterest listBoardPins."),
                                        operation,
                                        new ConnectionRef("pinterest", "pinterest"),
                                        input ->
                                                new ListBoardPinsInput(
                                                        input.boardId,
                                                        input.pageSize,
                                                        input.bookmark))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPinterestListBoardPins";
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
    // dex:explanation text:"Return the Pinterest listBoardPins result."
    public static final class ReturnResult implements Step<ListBoardPinsResult> {
        @Override
        public Class<ListBoardPinsResult> getInputType() {
            return ListBoardPinsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListBoardPinsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
