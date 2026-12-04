// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pinterest.ListBoardsFlow.Request;
import io.superdurable.dexconnectors.pinterest.PinterestSteps.ListBoardsResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read Pinterest listBoards once using the named project connection. */
public final class ListBoardsFlow implements Flow<Request> {
    /** Input for this Pinterest query. */
    public static final class Request {
        /** Maximum entries from 1 to 250. Zero selects 25. */
        public long pageSize;

        /** Opaque cursor from the previous page. Blank starts the first page. */
        public String bookmark;
    }

    private final QueryStep<Request, ListBoardsInput, BoardsPage, ListBoardsResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListBoardsFlow(Query<ListBoardsInput, BoardsPage> operation) {
        read =
                new QueryStep<Request, ListBoardsInput, BoardsPage, ListBoardsResult>(
                        PinterestSteps.newListBoardsStep(
                                        "ListBoards",
                                        Request.class,
                                        new StepAnnotations(
                                                "pinterest",
                                                "Pinterest",
                                                "Read Pinterest listBoards."),
                                        operation,
                                        new ConnectionRef("pinterest", "pinterest"),
                                        input ->
                                                new ListBoardsInput(input.pageSize, input.bookmark))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPinterestListBoards";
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
    // dex:explanation text:"Return the Pinterest listBoards result."
    public static final class ReturnResult implements Step<ListBoardsResult> {
        @Override
        public Class<ListBoardsResult> getInputType() {
            return ListBoardsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListBoardsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
