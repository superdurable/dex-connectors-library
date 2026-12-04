// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pinterest.GetBoardFlow.Request;
import io.superdurable.dexconnectors.pinterest.PinterestSteps.GetBoardResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read Pinterest getBoard once using the named project connection. */
public final class GetBoardFlow implements Flow<Request> {
    /** Input for this Pinterest query. */
    public static final class Request {
        /** Numeric identity of the containing board. */
        public String boardId;
    }

    private final QueryStep<Request, GetBoardInput, Board, GetBoardResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public GetBoardFlow(Query<GetBoardInput, Board> operation) {
        read =
                new QueryStep<Request, GetBoardInput, Board, GetBoardResult>(
                        PinterestSteps.newGetBoardStep(
                                        "GetBoard",
                                        Request.class,
                                        new StepAnnotations(
                                                "pinterest",
                                                "Pinterest",
                                                "Read Pinterest getBoard."),
                                        operation,
                                        new ConnectionRef("pinterest", "pinterest"),
                                        input -> new GetBoardInput(input.boardId))
                                .branch("found", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaPinterestGetBoard";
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
    // dex:explanation text:"Return the Pinterest getBoard result."
    public static final class ReturnResult implements Step<GetBoardResult> {
        @Override
        public Class<GetBoardResult> getInputType() {
            return GetBoardResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetBoardResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
