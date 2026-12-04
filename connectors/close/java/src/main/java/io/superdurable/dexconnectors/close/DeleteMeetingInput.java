// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeleteMeetingInput identifies a meeting activity to remove. */
public final class DeleteMeetingInput {
    /** MeetingID identifies the activity. */
    public final String meetingId;

    /** Construct the DeleteMeetingInput value. */
    @JsonCreator
    public DeleteMeetingInput(@JsonProperty("meetingId") String meetingId) {
        this.meetingId = meetingId == null ? "" : meetingId;
    }
}
