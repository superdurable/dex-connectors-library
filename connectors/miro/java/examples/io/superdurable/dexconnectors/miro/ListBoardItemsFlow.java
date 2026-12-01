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

/** Read one cursor page of items on the selected Miro board. */
public final class ListBoardItemsFlow implements Flow<ListBoardItemsFlow.Request> {
    private final Query<ListBoardItemsInput, BoardItemsPage> operation;

    /** Bind the Miro query when registering the Flow. */
    public ListBoardItemsFlow(Query<ListBoardItemsInput, BoardItemsPage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaMiroListBoardItems";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadBoardItems(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Miro board ID. */
        public String boardId;

        /** Optional cursor returned by the preceding page. */
        public String cursor;

        /** Maximum number of items, from 10 to 50. */
        public long limit;
    }

    // dex:group group-id:miro-board group-label:"Miro board"
    // dex:explanation text:"Read one cursor page of items on the selected Miro board."
    public static final class ReadBoardItems implements Step<Request> {
        private final Query<ListBoardItemsInput, BoardItemsPage> operation;

        ReadBoardItems(Query<ListBoardItemsInput, BoardItemsPage> operation) {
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
            QueryResult<BoardItemsPage> result = MiroExampleQueries.read(
                    context, operation, new ListBoardItemsInput(input.boardId, input.cursor, input.limit));
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("Miro listBoardItems selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
