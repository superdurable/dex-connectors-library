// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.smzdm;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** A page of matching products. */
public final class ProductPage {
    /** total is the provider-reported matching entry count. */
    public final long total;

    /** products contains at most 20 items from the first page. */
    public final List<Product> products;

    /** Restore ProductPage from Dex wire fields. */
    @JsonCreator
    public ProductPage(
            @JsonProperty("total") long total, @JsonProperty("products") List<Product> products) {
        this.total = total;
        this.products = products;
    }

    /** Public product metadata. */
    public static final class Product {
        /** title is the indexed product title. */
        public final String title;

        /** priceYuan is the provider-reported product price in Chinese yuan. */
        public final double priceYuan;

        /** Restore Product from Dex wire fields. */
        @JsonCreator
        public Product(
                @JsonProperty("title") String title, @JsonProperty("priceYuan") double priceYuan) {
            this.title = title == null ? "" : title;
            this.priceYuan = priceYuan;
        }
    }
}
