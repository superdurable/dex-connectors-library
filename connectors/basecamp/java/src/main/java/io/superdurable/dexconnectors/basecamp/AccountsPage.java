// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** One offset-based page of authorized accounts. */
public final class AccountsPage {
    /** accounts contains the visible customer accounts. */
    public final List<Account> accounts;

    /** offset is the zero-based offset used for this request. */
    public final long offset;

    /** limit is the maximum account count used for this request. */
    public final long limit;

    /** total is the provider's full account count. */
    public final long total;

    /** Restore AccountsPage from Dex wire fields. */
    @JsonCreator
    public AccountsPage(
            @JsonProperty("accounts") List<Account> accounts,
            @JsonProperty("offset") long offset,
            @JsonProperty("limit") long limit,
            @JsonProperty("total") long total) {
        this.accounts = accounts;
        this.offset = offset;
        this.limit = limit;
        this.total = total;
    }

    /** The public identity and display name of an account. */
    public static final class Account {
        /** id is the Basecamp account's numeric identifier. */
        public final String id;

        /** company is the customer account's display name. */
        public final String company;

        /** Restore Account from Dex wire fields. */
        @JsonCreator
        public Account(@JsonProperty("id") String id, @JsonProperty("company") String company) {
            this.id = id == null ? "" : id;
            this.company = company == null ? "" : company;
        }
    }
}
