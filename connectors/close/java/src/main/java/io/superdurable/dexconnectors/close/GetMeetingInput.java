// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** GetMeetingInput identifies a Close meeting activity. */
public final class GetMeetingInput {
    /** MeetingID is the Close acti_ identifier. */
    public final String meetingId;

    /** Construct the GetMeetingInput value. */
    @JsonCreator
    public GetMeetingInput(@JsonProperty("meetingId") String meetingId) {
        this.meetingId = meetingId == null ? "" : meetingId;
    }
}
