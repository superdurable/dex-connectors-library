// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.caoliao;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** One page of QR code metadata. */
public final class ListQRCodesOutput {
    /** qrCodes are the returned QR-code summaries, possibly empty. */
    public final List<QRCodeSummary> qrCodes;

    /** nextPageToken is the provider cursor; blank indicates no next page. */
    public final String nextPageToken;

    /** total is the number of matching QR codes reported by Caoliao. */
    public final long total;

    /** Restore ListQRCodesOutput from Dex wire fields. */
    @JsonCreator
    public ListQRCodesOutput(
            @JsonProperty("qrCodes") List<QRCodeSummary> qrCodes,
            @JsonProperty("nextPageToken") String nextPageToken,
            @JsonProperty("total") long total) {
        this.qrCodes = qrCodes;
        this.nextPageToken = nextPageToken == null ? "" : nextPageToken;
        this.total = total;
    }

    /** Public provider metadata for one QR code. */
    public static final class QRCodeSummary {
        /** name is the organization's QR-code name. */
        public final String name;

        /** coding identifies the QR code for later provider operations. */
        public final String coding;

        /** Restore QRCodeSummary from Dex wire fields. */
        @JsonCreator
        public QRCodeSummary(
                @JsonProperty("name") String name, @JsonProperty("coding") String coding) {
            this.name = name == null ? "" : name;
            this.coding = coding == null ? "" : coding;
        }
    }
}
