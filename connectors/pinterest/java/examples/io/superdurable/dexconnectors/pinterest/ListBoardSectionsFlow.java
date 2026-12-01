// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pinterest.ListBoardSectionsFlow.Request;
import io.superdurable.dexconnectors.pinterest.PinterestSteps.ListBoardSectionsResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read Pinterest listBoardSections once using the named project connection. */
public final class ListBoardSectionsFlow implements Flow<Request> {
    /** Input for this Pinterest query. */
    public static final class Request {
        /** Numeric identity of the containing board. */
        public String boardId;

        /** Maximum entries from 1 to 250. Zero selects 25. */
        public long pageSize;

        /** Opaque cursor from the previous page. Blank starts the first page. */
        public String bookmark;
    }

    private final QueryStep<
                    Request, ListBoardSectionsInput, BoardSectionsPage, ListBoardSectionsResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListBoardSectionsFlow(Query<ListBoardSectionsInput, BoardSectionsPage> operation) {
        read =
                new QueryStep<
                        Request,
                        ListBoardSectionsInput,
                        BoardSectionsPage,
                        ListBoardSectionsResult>(
                        PinterestSteps.newListBoardSectionsStep(
                                        "ListBoardSections",
                                        Request.class,
                                        new StepAnnotations(
                                                "pinterest",
                                                "Pinterest",
                                                "Read Pinterest listBoardSections."),
                                        operation,
                                        new ConnectionRef("pinterest", "pinterest"),
                                        input ->
                                                new ListBoardSectionsInput(
                                                        input.boardId,
                                                        input.pageSize,
                                                        input.bookmark))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPinterestListBoardSections";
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
    // dex:explanation text:"Return the Pinterest listBoardSections result."
    public static final class ReturnResult implements Step<ListBoardSectionsResult> {
        @Override
        public Class<ListBoardSectionsResult> getInputType() {
            return ListBoardSectionsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListBoardSectionsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
