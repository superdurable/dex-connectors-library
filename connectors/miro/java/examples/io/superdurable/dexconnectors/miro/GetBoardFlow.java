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

/** Read the ID and name of the selected Miro board. */
public final class GetBoardFlow implements Flow<GetBoardFlow.Request> {
    private final Query<GetBoardInput, BoardMetadata> operation;

    /** Bind the Miro query when registering the Flow. */
    public GetBoardFlow(Query<GetBoardInput, BoardMetadata> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaMiroGetBoard";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadBoard(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Miro board ID. */
        public String boardId;
    }

    // dex:group group-id:miro-board group-label:"Miro board"
    // dex:explanation text:"Read the ID and name of the selected Miro board."
    public static final class ReadBoard implements Step<Request> {
        private final Query<GetBoardInput, BoardMetadata> operation;

        ReadBoard(Query<GetBoardInput, BoardMetadata> operation) {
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
            QueryResult<BoardMetadata> result = MiroExampleQueries.read(
                    context, operation, new GetBoardInput(input.boardId));
            if (!"found".equals(result.getBranch())) {
                return StepDecision.forceFail("Miro getBoard selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
