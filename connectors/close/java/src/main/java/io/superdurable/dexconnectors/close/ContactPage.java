// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ContactPage contains a bounded contact page. */
public final class ContactPage {
    /** Contacts holds the returned contacts. */
    public final List<Contact> contacts;

    /** HasMore reports whether another page exists. */
    public final boolean hasMore;

    /** Construct the ContactPage value. */
    @JsonCreator
    public ContactPage(
            @JsonProperty("contacts") List<Contact> contacts,
            @JsonProperty("hasMore") boolean hasMore) {
        this.contacts =
                contacts == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(contacts));
        this.hasMore = hasMore;
    }
}
