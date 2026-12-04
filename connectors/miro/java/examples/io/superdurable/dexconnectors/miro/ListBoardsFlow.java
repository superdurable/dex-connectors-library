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

/** Read one page of Miro boards matching the search. */
public final class ListBoardsFlow implements Flow<ListBoardsFlow.Request> {
    private final Query<ListBoardsInput, BoardsPage> operation;

    /** Bind the Miro query when registering the Flow. */
    public ListBoardsFlow(Query<ListBoardsInput, BoardsPage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaMiroListBoards";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new SearchBoards(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Optional search against the board name or description. */
        public String query;

        /** Zero-based offset into the boards. */
        public long offset;

        /** Maximum number of boards, from 1 to 50. */
        public long limit;
    }

    // dex:group group-id:miro-board group-label:"Miro board"
    // dex:explanation text:"Read one page of Miro boards matching the search."
    public static final class SearchBoards implements Step<Request> {
        private final Query<ListBoardsInput, BoardsPage> operation;

        SearchBoards(Query<ListBoardsInput, BoardsPage> operation) {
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
            QueryResult<BoardsPage> result = MiroExampleQueries.read(
                    context, operation, new ListBoardsInput(input.query, input.offset, input.limit));
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("Miro listBoards selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
