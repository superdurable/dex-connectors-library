// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Customerio. */
public final class CustomerioSteps {
    private CustomerioSteps() {}

    /** Concrete Dex Step input for a GetCustomersByEmail result. */
    public static final class GetCustomersByEmailResult extends QueryResult<CustomerLookupPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetCustomersByEmailResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CustomerLookupPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the GetCustomersByEmail query to a named connection and configure its branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetCustomersByEmailInput,
                            CustomerLookupPage,
                            GetCustomersByEmailResult>
                    newGetCustomersByEmailStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetCustomersByEmailInput, CustomerLookupPage> operation,
                            ConnectionRef connection,
                            Function<I, GetCustomersByEmailInput> mapInput) {
        if (!"customerio".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Customerio connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetCustomersByEmailResult::new);
    }

    /** Concrete Dex Step input for a GetCampaign result. */
    public static final class GetCampaignResult extends QueryResult<CampaignSummary> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetCampaignResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CampaignSummary value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetCampaign query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetCampaignInput, CampaignSummary, GetCampaignResult>
                    newGetCampaignStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetCampaignInput, CampaignSummary> operation,
                            ConnectionRef connection,
                            Function<I, GetCampaignInput> mapInput) {
        if (!"customerio".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Customerio connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetCampaignResult::new);
    }

    /** Concrete Dex Step input for a ListCampaigns result. */
    public static final class ListCampaignsResult extends QueryResult<CampaignsPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListCampaignsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CampaignsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListCampaigns query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListCampaignsInput, CampaignsPage, ListCampaignsResult>
                    newListCampaignsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListCampaignsInput, CampaignsPage> operation,
                            ConnectionRef connection,
                            Function<I, ListCampaignsInput> mapInput) {
        if (!"customerio".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Customerio connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListCampaignsResult::new);
    }

    /** Concrete Dex Step input for a GetCampaignMetrics result. */
    public static final class GetCampaignMetricsResult extends QueryResult<CampaignMetrics> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetCampaignMetricsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CampaignMetrics value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetCampaignMetrics query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetCampaignMetricsInput, CampaignMetrics, GetCampaignMetricsResult>
                    newGetCampaignMetricsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetCampaignMetricsInput, CampaignMetrics> operation,
                            ConnectionRef connection,
                            Function<I, GetCampaignMetricsInput> mapInput) {
        if (!"customerio".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Customerio connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetCampaignMetricsResult::new);
    }
}
