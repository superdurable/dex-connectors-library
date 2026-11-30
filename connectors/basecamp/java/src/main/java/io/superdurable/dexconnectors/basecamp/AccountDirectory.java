// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.Duration;
import java.util.function.Function;

/** The Basecamp account query and its operation-specific Dex Step configuration. */
public final class AccountDirectory {
    private static final String CONNECTOR = "basecamp";
    private static final String OPERATION = "listAccounts";
    private static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(MapperFeature.ACCEPT_CASE_INSENSITIVE_PROPERTIES)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
                    .disable(MapperFeature.ALLOW_COERCION_OF_SCALARS)
                    .disable(
                            DeserializationFeature.ACCEPT_FLOAT_AS_INT,
                            DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES);

    static {
        com.fasterxml.jackson.databind.cfg.MutableCoercionConfig strings =
                JSON.coercionConfigFor(com.fasterxml.jackson.databind.type.LogicalType.Textual);
        for (com.fasterxml.jackson.databind.cfg.CoercionInputShape shape :
                new com.fasterxml.jackson.databind.cfg.CoercionInputShape[] {
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Integer,
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Float,
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Boolean
                }) {
            strings.setCoercion(shape, com.fasterxml.jackson.databind.cfg.CoercionAction.Fail);
        }
    }

    private static final QueryDefinition DEFINITION = BasecampQueryClient.loadDefinition(OPERATION);

    private AccountDirectory() {}

    /** Select a page of authorized accounts. */
    public static final class ListAccountsInput {
        /**
         * offset is the zero-based number of accounts to skip; zero starts at the first account.
         */
        @com.fasterxml.jackson.annotation.JsonInclude(
                com.fasterxml.jackson.annotation.JsonInclude.Include.NON_DEFAULT)
        public final long offset;

        /** limit is the maximum account count; zero uses the provider default of 100. */
        @com.fasterxml.jackson.annotation.JsonInclude(
                com.fasterxml.jackson.annotation.JsonInclude.Include.NON_DEFAULT)
        public final long limit;

        /** Restore ListAccountsInput from Dex wire fields. */
        @JsonCreator
        public ListAccountsInput(
                @JsonProperty("offset") long offset, @JsonProperty("limit") long limit) {
            this.offset = offset;
            this.limit = limit;
        }
    }

    /** Concrete Dex Step input for an account result. */
    public static final class ListAccountsResult extends QueryResult<AccountsPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListAccountsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") AccountsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the account query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListAccountsInput, AccountsPage, ListAccountsResult>
                    newListAccountsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListAccountsInput, AccountsPage> operation,
                            ConnectionRef connection,
                            Function<I, ListAccountsInput> mapInput) {
        if (!CONNECTOR.equals(connection.getProvider())) {
            throw new IllegalArgumentException("Basecamp connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListAccountsResult::new);
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ListAccountsOperation fromProject(LoadedProject project, String connectionName) {
        return new ListAccountsOperation(
                BasecampQueryClient.fromProject(project, connectionName, false));
    }

    /** Reads one account list using bounded responses and a redirect-safe transport. */
    public static final class ListAccountsOperation
            implements Query<ListAccountsInput, AccountsPage> {
        private final BasecampQueryClient client;
        private static final BasecampQueryClient.Outcome<AccountsPage> OUTCOME =
                new BasecampQueryClient.Outcome<>(
                        OPERATION,
                        () -> new AccountsPage(java.util.Collections.emptyList(), 0, 0, 0));

        private ListAccountsOperation(BasecampQueryClient client) {
            this.client = client;
        }

        /** Use the deployment origin and the timeout and byte limit from the manifest. */
        public ListAccountsOperation(
                CredentialProvider<BasecampCredentials> credentials, String baseUrl) {
            this(
                    credentials,
                    baseUrl,
                    new ProviderHttpClient(
                            Duration.ofSeconds(15),
                            java.net.URI.create(baseUrl).getScheme().equalsIgnoreCase("http")
                                    ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                    : AddressPolicy.PUBLIC_HTTPS),
                    1048576);
        }

        /** Use a configured provider base URL, transport and positive response size limit. */
        public ListAccountsOperation(
                CredentialProvider<BasecampCredentials> credentials,
                String baseUrl,
                ProviderHttpTransport transport,
                int maxResponseBytes) {
            this(new BasecampQueryClient(credentials, baseUrl, transport, maxResponseBytes));
        }

        @Override
        public QueryDefinition definition() {
            return DEFINITION;
        }

        @Override
        public QueryAttempt<AccountsPage> invoke(Call call, ListAccountsInput input)
                throws InterruptedException {
            if (input.offset < 0 || input.limit < 0 || input.limit > 100)
                return OUTCOME.failed(
                        "defect", FailureKind.VALIDATION, "Invalid Basecamp offset or limit");
            long limit = input.limit == 0 ? 100 : input.limit;
            return client.read(
                    call,
                    "/authorization.json",
                    false,
                    OUTCOME,
                    body -> decodePage(body, input.offset, limit));
        }
    }

    private static final class ProviderPage {
        public ProviderAccount[] accounts;
    }

    private static final class ProviderAccount {
        public long id;
        public String name;
        public String product;
    }

    private static AccountsPage decodePage(byte[] body, long offset, long limit)
            throws IOException {
        ProviderPage page = JSON.readValue(body, ProviderPage.class);
        if (page == null || page.accounts == null)
            throw new IOException("Invalid Basecamp account");
        java.util.Set<Long> seen = new java.util.HashSet<>();
        java.util.List<AccountsPage.Account> accounts = new java.util.ArrayList<>();
        long total = 0;
        for (ProviderAccount account : page.accounts) {
            if (account == null) throw new IOException("Invalid Basecamp account");
            if (!"bc3".equals(account.product)) continue;
            if (account.id <= 0
                    || account.id > 9007199254740991L
                    || account.name == null
                    || account.name.isEmpty()
                    || !seen.add(account.id)) throw new IOException("Invalid Basecamp account");
            if (total >= offset && total - offset < limit)
                accounts.add(new AccountsPage.Account(Long.toString(account.id), account.name));
            total++;
        }
        return new AccountsPage(accounts, offset, limit, total);
    }
}
