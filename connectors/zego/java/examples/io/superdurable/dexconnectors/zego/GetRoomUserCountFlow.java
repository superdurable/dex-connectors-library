// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zego;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.zego.GetRoomUserCountFlow.RoomSelection;
import io.superdurable.dexconnectors.zego.ZegoSteps.*;

/** Read the room member count. */
public final class GetRoomUserCountFlow implements Flow<RoomSelection> {
    /** Select an existing ZIM room for the example Worker. */
    public static final class RoomSelection {
        /** Room ID assigned by the application that created the room. */
        public String roomId;
    }

    private final QueryStep<
                    RoomSelection,
                    GetRoomUserCountInput,
                    GetRoomUserCountOutput,
                    GetRoomUserCountResult>
            query;
    private final ReturnRoomCount complete = new ReturnRoomCount();

    /** Bind the Zego query when the Worker registers this Flow. */
    public GetRoomUserCountFlow(Query<GetRoomUserCountInput, GetRoomUserCountOutput> operation) {
        query =
                new QueryStep<
                        RoomSelection,
                        GetRoomUserCountInput,
                        GetRoomUserCountOutput,
                        GetRoomUserCountResult>(
                        ZegoSteps.newGetRoomUserCountStep(
                                        "GetRoomUserCount",
                                        RoomSelection.class,
                                        new StepAnnotations(
                                                "room", "Room", "Read the room member count."),
                                        operation,
                                        new ConnectionRef("zego", "zego"),
                                        input -> new GetRoomUserCountInput(input.roomId))
                                .branch("found", ReturnRoomCount.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaZegoGetRoomUserCount";
    }

    @Override
    public StepList<RoomSelection> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:room group-label:"Room"
    // dex:explanation text:"Return the room member count."
    public static final class ReturnRoomCount implements Step<GetRoomUserCountResult> {
        @Override
        public Class<GetRoomUserCountResult> getInputType() {
            return GetRoomUserCountResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetRoomUserCountResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
