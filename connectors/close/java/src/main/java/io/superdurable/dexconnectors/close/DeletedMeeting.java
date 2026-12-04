// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeletedMeeting confirms that a meeting activity is absent. */
public final class DeletedMeeting {
    /** MeetingID identifies the absent meeting. */
    public final String meetingId;

    /** Construct the DeletedMeeting value. */
    @JsonCreator
    public DeletedMeeting(@JsonProperty("meetingId") String meetingId) {
        this.meetingId = meetingId == null ? "" : meetingId;
    }
}
