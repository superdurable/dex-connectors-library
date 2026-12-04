// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;
import io.superdurable.dexconnectors.sdk.QueryStep;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.StepAnnotations;
import java.util.function.Function;

/** Typed Dex Step factories for Meta Ads Insights. */
public final class MetaAdsInsightsSteps {
    private MetaAdsInsightsSteps() {}

    /**
     * Build a GetAd Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Meta Ads Insights query
     * @param connection the Meta Ads Insights connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, GetAdInput, AdMetadata, GetAdResult>
            newGetAdStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<GetAdInput, AdMetadata> operation, ConnectionRef connection,
                    Function<Input, GetAdInput> mapInput) {
        if (!"meta-ads-insights".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Meta Ads Insights connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                GetAdResult::new);
    }

    /** Typed Dex result from GetAd. */
    public static final class GetAdResult extends QueryResult<AdMetadata> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public GetAdResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") AdMetadata value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a ListAds Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Meta Ads Insights query
     * @param connection the Meta Ads Insights connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, ListMarketingObjectsInput, MarketingObjectsPage, ListAdsResult>
            newListAdsStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<ListMarketingObjectsInput, MarketingObjectsPage> operation, ConnectionRef connection,
                    Function<Input, ListMarketingObjectsInput> mapInput) {
        if (!"meta-ads-insights".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Meta Ads Insights connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                ListAdsResult::new);
    }

    /** Typed Dex result from ListAds. */
    public static final class ListAdsResult extends QueryResult<MarketingObjectsPage> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public ListAdsResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") MarketingObjectsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a ListAdSets Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Meta Ads Insights query
     * @param connection the Meta Ads Insights connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, ListMarketingObjectsInput, MarketingObjectsPage, ListAdSetsResult>
            newListAdSetsStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<ListMarketingObjectsInput, MarketingObjectsPage> operation, ConnectionRef connection,
                    Function<Input, ListMarketingObjectsInput> mapInput) {
        if (!"meta-ads-insights".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Meta Ads Insights connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                ListAdSetsResult::new);
    }

    /** Typed Dex result from ListAdSets. */
    public static final class ListAdSetsResult extends QueryResult<MarketingObjectsPage> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public ListAdSetsResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") MarketingObjectsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a ListCampaigns Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Meta Ads Insights query
     * @param connection the Meta Ads Insights connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, ListMarketingObjectsInput, MarketingObjectsPage, ListCampaignsResult>
            newListCampaignsStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<ListMarketingObjectsInput, MarketingObjectsPage> operation, ConnectionRef connection,
                    Function<Input, ListMarketingObjectsInput> mapInput) {
        if (!"meta-ads-insights".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Meta Ads Insights connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                ListCampaignsResult::new);
    }

    /** Typed Dex result from ListCampaigns. */
    public static final class ListCampaignsResult extends QueryResult<MarketingObjectsPage> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public ListCampaignsResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") MarketingObjectsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Build a GetInsights Step with its manifest branches and timing defaults.
     *
     * @param <Input> the Dex Step input type
     * @param stepType the stable Dex Step type name
     * @param inputType the Step input class
     * @param annotations the Step group and explanation
     * @param operation the bound Meta Ads Insights query
     * @param connection the Meta Ads Insights connection used by this Step
     * @param mapInput the mapping from Step input to query input
     * @return the builder used to wire the required success branch
     * @throws IllegalArgumentException if the connection is for another provider
     */
    public static <Input> QueryStep.ConfigBuilder<Input, GetInsightsInput, InsightsPage, GetInsightsResult>
            newGetInsightsStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<GetInsightsInput, InsightsPage> operation, ConnectionRef connection,
                    Function<Input, GetInsightsInput> mapInput) {
        if (!"meta-ads-insights".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Meta Ads Insights connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                GetInsightsResult::new);
    }

    /** Typed Dex result from GetInsights. */
    public static final class GetInsightsResult extends QueryResult<InsightsPage> {
        /**
         * Reconstruct the recorded query result.
         *
         * @param branch the selected branch name
         * @param value the output carried by that branch
         * @param receipt the query receipt
         * @param failure the failure, or null for a successful result
         */
        @JsonCreator
        public GetInsightsResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") InsightsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }
}
