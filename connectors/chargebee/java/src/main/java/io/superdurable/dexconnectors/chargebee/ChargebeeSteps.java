// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Chargebee. */
public final class ChargebeeSteps {
    private ChargebeeSteps() {}

    /** Concrete Dex Step input for a GetSubscription result. */
    public static final class GetSubscriptionResult extends QueryResult<SubscriptionStatus> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetSubscriptionResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SubscriptionStatus value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetSubscription query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetSubscriptionInput, SubscriptionStatus, GetSubscriptionResult>
                    newGetSubscriptionStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetSubscriptionInput, SubscriptionStatus> operation,
                            ConnectionRef connection,
                            Function<I, GetSubscriptionInput> mapInput) {
        if (!"chargebee".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Chargebee connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetSubscriptionResult::new);
    }

    /** Concrete Dex Step input for a ListSubscriptions result. */
    public static final class ListSubscriptionsResult extends QueryResult<SubscriptionPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListSubscriptionsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SubscriptionPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListSubscriptions query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListSubscriptionsInput, SubscriptionPage, ListSubscriptionsResult>
                    newListSubscriptionsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListSubscriptionsInput, SubscriptionPage> operation,
                            ConnectionRef connection,
                            Function<I, ListSubscriptionsInput> mapInput) {
        if (!"chargebee".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Chargebee connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListSubscriptionsResult::new);
    }

    /** Concrete Dex Step input for a GetCustomer result. */
    public static final class GetCustomerResult extends QueryResult<CustomerIdentity> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetCustomerResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CustomerIdentity value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetCustomer query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetCustomerInput, CustomerIdentity, GetCustomerResult>
                    newGetCustomerStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetCustomerInput, CustomerIdentity> operation,
                            ConnectionRef connection,
                            Function<I, GetCustomerInput> mapInput) {
        if (!"chargebee".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Chargebee connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetCustomerResult::new);
    }

    /** Concrete Dex Step input for a ListCustomers result. */
    public static final class ListCustomersResult extends QueryResult<CustomerPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListCustomersResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CustomerPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListCustomers query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListCustomersInput, CustomerPage, ListCustomersResult>
                    newListCustomersStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListCustomersInput, CustomerPage> operation,
                            ConnectionRef connection,
                            Function<I, ListCustomersInput> mapInput) {
        if (!"chargebee".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Chargebee connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListCustomersResult::new);
    }

    /** Concrete Dex Step input for a GetInvoice result. */
    public static final class GetInvoiceResult extends QueryResult<InvoiceStatus> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetInvoiceResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InvoiceStatus value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetInvoice query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetInvoiceInput, InvoiceStatus, GetInvoiceResult>
                    newGetInvoiceStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetInvoiceInput, InvoiceStatus> operation,
                            ConnectionRef connection,
                            Function<I, GetInvoiceInput> mapInput) {
        if (!"chargebee".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Chargebee connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetInvoiceResult::new);
    }

    /** Concrete Dex Step input for a ListInvoices result. */
    public static final class ListInvoicesResult extends QueryResult<InvoicePage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListInvoicesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InvoicePage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListInvoices query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListInvoicesInput, InvoicePage, ListInvoicesResult>
                    newListInvoicesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListInvoicesInput, InvoicePage> operation,
                            ConnectionRef connection,
                            Function<I, ListInvoicesInput> mapInput) {
        if (!"chargebee".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Chargebee connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListInvoicesResult::new);
    }

    /** Concrete Dex Step input for a GetEvent result. */
    public static final class GetEventResult extends QueryResult<EventSummary> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetEventResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EventSummary value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetEvent query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetEventInput, EventSummary, GetEventResult> newGetEventStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetEventInput, EventSummary> operation,
                    ConnectionRef connection,
                    Function<I, GetEventInput> mapInput) {
        if (!"chargebee".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Chargebee connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetEventResult::new);
    }

    /** Concrete Dex Step input for a ListEvents result. */
    public static final class ListEventsResult extends QueryResult<EventPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListEventsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") EventPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListEvents query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListEventsInput, EventPage, ListEventsResult>
                    newListEventsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListEventsInput, EventPage> operation,
                            ConnectionRef connection,
                            Function<I, ListEventsInput> mapInput) {
        if (!"chargebee".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Chargebee connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListEventsResult::new);
    }
}
