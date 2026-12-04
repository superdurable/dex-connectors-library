// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** A page of board members with offsets. */
public final class BoardMembersPage {
    /** Board members in provider order. */
    public final List<BoardMember> members;
    /** Zero-based page start. */
    public final long offset;
    /** Provider-reported number of members. */
    public final long total;

    /**
     * Construct this value from its Miro fields.
     *
     * @param members Board members in provider order.
     * @param offset Zero-based page start.
     * @param total Provider-reported number of members.
     */
    @JsonCreator
    public BoardMembersPage(
            @JsonProperty("members") List<BoardMember> members,
            @JsonProperty("offset") long offset,
            @JsonProperty("total") long total) {
        this.members = members == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(members));
        this.offset = offset;
        this.total = total;
    }
}
