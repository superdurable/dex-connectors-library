// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** UpdateMeetingInput replaces selected fields on a meeting activity. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class UpdateMeetingInput {

    /** MeetingID identifies the activity. */
    public final String meetingId;

    /** UserNoteHTML replaces the rich text note when present; empty clears it. */
    public final String userNoteHTML;

    /** OutcomeID replaces the Close meeting outcome when present. */
    public final String outcomeId;

    /** Construct the UpdateMeetingInput value. */
    @JsonCreator
    public UpdateMeetingInput(
            @JsonProperty("meetingId") String meetingId,
            @JsonProperty("userNoteHTML") String userNoteHTML,
            @JsonProperty("outcomeId") String outcomeId) {
        this.meetingId = meetingId == null ? "" : meetingId;
        this.userNoteHTML = userNoteHTML;
        this.outcomeId = outcomeId;
    }
}
