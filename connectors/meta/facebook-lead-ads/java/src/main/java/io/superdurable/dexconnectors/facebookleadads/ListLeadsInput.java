// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

import com.fasterxml.jackson.annotation.*;

/** ListLeadsInput selects one page of leads from a Page lead form. */
public final class ListLeadsInput {
    /** FormID is the numeric form ID returned by listLeadForms. */
    @JsonProperty("formId")
    public final String formId;

    /** After is an opaque cursor from an earlier page; blank starts at the first page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    @JsonProperty("after")
    public final String after;

    /** Construct ListLeadsInput from its wire fields. */
    @JsonCreator
    public ListLeadsInput(
            @JsonProperty("formId") String formId, @JsonProperty("after") String after) {
        this.formId = formId == null ? "" : formId;
        this.after = after == null ? "" : after;
    }
}
