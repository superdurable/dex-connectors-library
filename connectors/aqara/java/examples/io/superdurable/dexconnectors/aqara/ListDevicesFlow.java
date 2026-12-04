// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.aqara;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.aqara.DeviceList.ListDevicesResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read Aqara listDevices once using the named project connection. */
public final class ListDevicesFlow implements Flow<ListDevicesFlow.Request> {
    /** Select the page to read from the project's authorized devices. */
    public static final class Request {
        /** One-based page number. Zero selects page one. */
        public long pageNum;

        /** Device count from 1 to 100. Zero selects fifty devices. */
        public long pageSize;
    }

    private final QueryStep<Request, ListDevicesInput, DevicePage, ListDevicesResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListDevicesFlow(Query<ListDevicesInput, DevicePage> operation) {
        read =
                new QueryStep<Request, ListDevicesInput, DevicePage, ListDevicesResult>(
                        DeviceList.newListDevicesStep(
                                        "ListDevices",
                                        Request.class,
                                        new StepAnnotations(
                                                "aqara", "Aqara", "Read Aqara listDevices."),
                                        operation,
                                        new ConnectionRef("aqara", "aqara"),
                                        input ->
                                                new ListDevicesInput(input.pageNum, input.pageSize))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAqaraListDevices";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:aqara group-label:"Aqara"
    // dex:explanation text:"Return the Aqara listDevices result."
    public static final class ReturnResult implements Step<ListDevicesResult> {
        @Override
        public Class<ListDevicesResult> getInputType() {
            return ListDevicesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListDevicesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
