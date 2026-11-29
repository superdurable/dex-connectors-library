// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ContactPage contains one page of contacts and its next cursor. */
public final class ContactPage {
    /** Contacts are the records in this page. */
    public final List<ContactRecord> contacts;

    /** NextCursor is blank for the final page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextCursor;

    /** Construct the Harvest ContactPage value. */
    @JsonCreator
    public ContactPage(
            @JsonProperty("contacts") List<ContactRecord> contacts,
            @JsonProperty("nextCursor") String nextCursor) {
        this.contacts = contacts == null ? Collections.emptyList() : contacts;
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
