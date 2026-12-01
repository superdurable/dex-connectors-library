// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pinterest.ListBoardSectionPinsFlow.Request;
import io.superdurable.dexconnectors.pinterest.PinterestSteps.ListBoardSectionPinsResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read Pinterest listBoardSectionPins once using the named project connection. */
public final class ListBoardSectionPinsFlow implements Flow<Request> {
    /** Input for this Pinterest query. */
    public static final class Request {
        /** Numeric identity of the containing board. */
        public String boardId;

        /** Numeric board section identity. */
        public String sectionId;

        /** Maximum entries from 1 to 250. Zero selects 25. */
        public long pageSize;

        /** Opaque cursor from the previous page. Blank starts the first page. */
        public String bookmark;
    }

    private final QueryStep<
                    Request, ListBoardSectionPinsInput, PinsPage, ListBoardSectionPinsResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListBoardSectionPinsFlow(Query<ListBoardSectionPinsInput, PinsPage> operation) {
        read =
                new QueryStep<
                        Request, ListBoardSectionPinsInput, PinsPage, ListBoardSectionPinsResult>(
                        PinterestSteps.newListBoardSectionPinsStep(
                                        "ListBoardSectionPins",
                                        Request.class,
                                        new StepAnnotations(
                                                "pinterest",
                                                "Pinterest",
                                                "Read Pinterest listBoardSectionPins."),
                                        operation,
                                        new ConnectionRef("pinterest", "pinterest"),
                                        input ->
                                                new ListBoardSectionPinsInput(
                                                        input.boardId,
                                                        input.sectionId,
                                                        input.pageSize,
                                                        input.bookmark))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPinterestListBoardSectionPins";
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
    // dex:explanation text:"Return the Pinterest listBoardSectionPins result."
    public static final class ReturnResult implements Step<ListBoardSectionPinsResult> {
        @Override
        public Class<ListBoardSectionPinsResult> getInputType() {
            return ListBoardSectionPinsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListBoardSectionPinsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
