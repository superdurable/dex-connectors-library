// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** MeetingActivity contains a Close meeting and its user supplied note. */
public final class MeetingActivity {
    /** ID is the provider-assigned activity identifier. */
    public final String id;

    /** LeadID identifies the parent lead. */
    public final String leadId;

    /** Title is the meeting title. */
    public final String title;

    /** Status is the provider's meeting state. */
    public final String status;

    /** StartsAt is the provider timestamp for the meeting start. */
    public final String startsAt;

    /** EndsAt is the provider timestamp for the meeting end. */
    public final String endsAt;

    /** UserNoteHTML is the rich text note on the meeting. */
    public final String userNoteHTML;

    /** Construct the MeetingActivity value. */
    @JsonCreator
    public MeetingActivity(
            @JsonProperty("id") String id,
            @JsonProperty("leadId") String leadId,
            @JsonProperty("title") String title,
            @JsonProperty("status") String status,
            @JsonProperty("startsAt") String startsAt,
            @JsonProperty("endsAt") String endsAt,
            @JsonProperty("userNoteHTML") String userNoteHTML) {
        this.id = id == null ? "" : id;
        this.leadId = leadId == null ? "" : leadId;
        this.title = title == null ? "" : title;
        this.status = status == null ? "" : status;
        this.startsAt = startsAt == null ? "" : startsAt;
        this.endsAt = endsAt == null ? "" : endsAt;
        this.userNoteHTML = userNoteHTML == null ? "" : userNoteHTML;
    }
}
