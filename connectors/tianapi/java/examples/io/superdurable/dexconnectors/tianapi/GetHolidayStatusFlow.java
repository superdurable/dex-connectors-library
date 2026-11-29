// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tianapi;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.tianapi.GetHolidayStatusFlow.HolidayStatusRequest;
import io.superdurable.dexconnectors.tianapi.HolidayStatusSteps.*;

/** Look up one Chinese calendar date. */
public final class GetHolidayStatusFlow implements Flow<HolidayStatusRequest> {
    /** Form input for this TianAPI Flow. */
    public static final class HolidayStatusRequest {
        /** Gregorian calendar date in YYYY-MM-DD format. */
        public String date;

        /** Create a request for Dex Web. */
        public HolidayStatusRequest() {}

        /** Select the calendar date to query. */
        public HolidayStatusRequest(String date) {
            this.date = date;
        }
    }

    private final QueryStep<
                    HolidayStatusRequest,
                    GetHolidayStatusInput,
                    GetHolidayStatusOutput,
                    GetHolidayStatusResult>
            query;
    private final ReturnGetHolidayStatusOutput complete = new ReturnGetHolidayStatusOutput();

    /** Bind the TianAPI query when the Worker registers this Flow. */
    public GetHolidayStatusFlow(Query<GetHolidayStatusInput, GetHolidayStatusOutput> operation) {
        query =
                new QueryStep<
                        HolidayStatusRequest,
                        GetHolidayStatusInput,
                        GetHolidayStatusOutput,
                        GetHolidayStatusResult>(
                        HolidayStatusSteps.newGetHolidayStatusStep(
                                        "GetHolidayStatus",
                                        HolidayStatusRequest.class,
                                        new StepAnnotations(
                                                "calendar",
                                                "TianAPI holiday status",
                                                "Look up the official holiday classification for the requested date."),
                                        operation,
                                        new ConnectionRef("tianapi", "tianapi"),
                                        input -> new GetHolidayStatusInput(input.date))
                                .branch("found", ReturnGetHolidayStatusOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTianAPIGetHolidayStatus";
    }

    @Override
    public StepList<HolidayStatusRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:calendar group-label:"TianAPI holiday status"
    // dex:explanation text:"Return the TianAPI result."
    public static final class ReturnGetHolidayStatusOutput implements Step<GetHolidayStatusResult> {
        @Override
        public Class<GetHolidayStatusResult> getInputType() {
            return GetHolidayStatusResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetHolidayStatusResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
