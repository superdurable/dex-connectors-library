// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import io.superdurable.dex.Context;
import io.superdurable.dex.Flow;
import io.superdurable.dex.PersistenceSchema;
import io.superdurable.dex.Step;
import io.superdurable.dex.StepDecision;
import io.superdurable.dex.StepList;
import io.superdurable.dex.StepOptions;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;

/** Read the type and available text of the selected Miro board item. */
public final class GetBoardItemFlow implements Flow<GetBoardItemFlow.Request> {
    private final Query<GetBoardItemInput, BoardItemMetadata> operation;

    /** Bind the Miro query when registering the Flow. */
    public GetBoardItemFlow(Query<GetBoardItemInput, BoardItemMetadata> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaMiroGetBoardItem";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadBoardItem(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Miro board ID. */
        public String boardId;

        /** Miro board item ID. */
        public String itemId;
    }

    // dex:group group-id:miro-board group-label:"Miro board"
    // dex:explanation text:"Read the type and available text of the selected Miro board item."
    public static final class ReadBoardItem implements Step<Request> {
        private final Query<GetBoardItemInput, BoardItemMetadata> operation;

        ReadBoardItem(Query<GetBoardItemInput, BoardItemMetadata> operation) {
            this.operation = operation;
        }

        @Override
        public Class<Request> getInputType() {
            return Request.class;
        }

        @Override
        public StepOptions getStepOptions() {
            return MiroExampleQueries.stepOptions(operation);
        }

        @Override
        public StepDecision execute(Context context, Request input) {
            QueryResult<BoardItemMetadata> result = MiroExampleQueries.read(
                    context, operation, new GetBoardItemInput(input.boardId, input.itemId));
            if (!"found".equals(result.getBranch())) {
                return StepDecision.forceFail("Miro getBoardItem selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
