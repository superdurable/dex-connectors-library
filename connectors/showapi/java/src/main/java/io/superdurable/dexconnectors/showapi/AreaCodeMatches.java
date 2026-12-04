// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.showapi;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** Ordered matches for one ShowAPI weather area lookup. */
public final class AreaCodeMatches {
    /** Up to 100 regions, each usable for a forecast request. */
    public final List<AreaCodeMatch> matches;

    /** Restore matches from a Dex result. */
    @JsonCreator
    public AreaCodeMatches(@JsonProperty("matches") List<AreaCodeMatch> matches) {
        this.matches = java.util.Collections.unmodifiableList(new java.util.ArrayList<>(matches));
    }

    /** One ShowAPI region. */
    public static final class AreaCodeMatch {
        /** Province, empty when omitted by ShowAPI. */
        public final String province;

        /** Matching city or district name. */
        public final String area;

        /** Region code for forecast requests. */
        public final String areaCode;

        /** Restore one match from a Dex result. */
        @JsonCreator
        public AreaCodeMatch(
                @JsonProperty("province") String province,
                @JsonProperty("area") String area,
                @JsonProperty("areaCode") String areaCode) {
            this.province = province;
            this.area = area;
            this.areaCode = areaCode;
        }
    }
}
