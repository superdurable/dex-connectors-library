// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.onebound;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** A page of matching products. */
public final class ProductSearchPage {
    /** pageNumber is the provider's one-based page number. */
    public final long pageNumber;

    /** total is the provider's total matching product count. */
    public final long total;

    /** products contains at most 40 product listings. */
    public final List<ProductSearchItem> products;

    /** Restore ProductSearchPage from Dex wire fields. */
    @JsonCreator
    public ProductSearchPage(
            @JsonProperty("pageNumber") long pageNumber,
            @JsonProperty("total") long total,
            @JsonProperty("products") List<ProductSearchItem> products) {
        this.pageNumber = pageNumber;
        this.total = total;
        this.products = products;
    }

    /** Public product metadata. */
    public static final class ProductSearchItem {
        /** productID is 1688's product identifier. */
        public final String productID;

        /** title is the public listing title. */
        public final String title;

        /** price is the provider's displayed price string. */
        public final String price;

        /** detailURL is the public 1688 product page. */
        public final String detailURL;

        /** Restore ProductSearchItem from Dex wire fields. */
        @JsonCreator
        public ProductSearchItem(
                @JsonProperty("productID") String productID,
                @JsonProperty("title") String title,
                @JsonProperty("price") String price,
                @JsonProperty("detailURL") String detailURL) {
            this.productID = productID == null ? "" : productID;
            this.title = title == null ? "" : title;
            this.price = price == null ? "" : price;
            this.detailURL = detailURL == null ? "" : detailURL;
        }
    }
}
