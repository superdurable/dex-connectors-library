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

/** Read one page of member IDs and roles on the selected Miro board. */
public final class ListBoardMembersFlow implements Flow<ListBoardMembersFlow.Request> {
    private final Query<ListBoardMembersInput, BoardMembersPage> operation;

    /** Bind the Miro query when registering the Flow. */
    public ListBoardMembersFlow(Query<ListBoardMembersInput, BoardMembersPage> operation) {
        this.operation = operation;
    }

    @Override
    public String getFlowType() {
        return "JavaMiroListBoardMembers";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(new ReadBoardMembers(operation));
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input submitted when starting the Flow. */
    public static final class Request {
        /** Miro board ID. */
        public String boardId;

        /** Zero-based offset into the board members. */
        public long offset;

        /** Maximum number of members, from 1 to 50. */
        public long limit;
    }

    // dex:group group-id:miro-board group-label:"Miro board"
    // dex:explanation text:"Read one page of member IDs and roles on the selected Miro board."
    public static final class ReadBoardMembers implements Step<Request> {
        private final Query<ListBoardMembersInput, BoardMembersPage> operation;

        ReadBoardMembers(Query<ListBoardMembersInput, BoardMembersPage> operation) {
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
            QueryResult<BoardMembersPage> result = MiroExampleQueries.read(
                    context, operation, new ListBoardMembersInput(input.boardId, input.offset, input.limit));
            if (!"listed".equals(result.getBranch())) {
                return StepDecision.forceFail("Miro listBoardMembers selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
