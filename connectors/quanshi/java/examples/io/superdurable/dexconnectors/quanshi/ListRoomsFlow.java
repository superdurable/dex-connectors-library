// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.quanshi;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.quanshi.QuanshiSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the room list. */
public final class ListRoomsFlow implements Flow<ListRoomsFlow.RoomRequest> {
    /** Start this query for the rooms visible to this connection. */
    @com.fasterxml.jackson.annotation.JsonPropertyOrder
    public static final class RoomRequest {}

    private final QueryStep<RoomRequest, ListRoomsInput, ListRoomsOutput, ListRoomsResult> query;
    private final ReturnRooms complete = new ReturnRooms();

    /** Bind the Quanshi query when the Worker registers this Flow. */
    public ListRoomsFlow(Query<ListRoomsInput, ListRoomsOutput> operation) {
        query =
                new QueryStep<RoomRequest, ListRoomsInput, ListRoomsOutput, ListRoomsResult>(
                        QuanshiSteps.newListRoomsStep(
                                        "ListRooms",
                                        RoomRequest.class,
                                        new StepAnnotations(
                                                "quanshi", "Quanshi", "Read the room list."),
                                        operation,
                                        new ConnectionRef("quanshi", "quanshi"),
                                        input -> new ListRoomsInput())
                                .branch("listed", ReturnRooms.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaQuanshiListRooms";
    }

    @Override
    public StepList<RoomRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:quanshi group-label:"Quanshi"
    // dex:explanation text:"Return the room list."
    public static final class ReturnRooms implements Step<ListRoomsResult> {
        @Override
        public Class<ListRoomsResult> getInputType() {
            return ListRoomsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListRoomsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
