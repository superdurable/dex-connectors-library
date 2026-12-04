// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for FacebookLeadAds. */
public final class FacebookLeadAdsSteps {
    private FacebookLeadAdsSteps() {}

    /** Concrete Dex Step input for a GetLead result. */
    public static final class GetLeadResult extends QueryResult<LeadMetadata> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetLeadResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") LeadMetadata value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetLead query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetLeadInput, LeadMetadata, GetLeadResult> newGetLeadStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetLeadInput, LeadMetadata> operation,
                    ConnectionRef connection,
                    Function<I, GetLeadInput> mapInput) {
        if (!"facebook-lead-ads".equals(connection.getProvider())) {
            throw new IllegalArgumentException("FacebookLeadAds connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetLeadResult::new);
    }

    /** Concrete Dex Step input for a ListLeadForms result. */
    public static final class ListLeadFormsResult extends QueryResult<LeadFormsPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListLeadFormsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") LeadFormsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListLeadForms query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListLeadFormsInput, LeadFormsPage, ListLeadFormsResult>
                    newListLeadFormsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListLeadFormsInput, LeadFormsPage> operation,
                            ConnectionRef connection,
                            Function<I, ListLeadFormsInput> mapInput) {
        if (!"facebook-lead-ads".equals(connection.getProvider())) {
            throw new IllegalArgumentException("FacebookLeadAds connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListLeadFormsResult::new);
    }

    /** Concrete Dex Step input for a ListLeads result. */
    public static final class ListLeadsResult extends QueryResult<LeadsPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListLeadsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") LeadsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListLeads query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListLeadsInput, LeadsPage, ListLeadsResult> newListLeadsStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<ListLeadsInput, LeadsPage> operation,
                    ConnectionRef connection,
                    Function<I, ListLeadsInput> mapInput) {
        if (!"facebook-lead-ads".equals(connection.getProvider())) {
            throw new IllegalArgumentException("FacebookLeadAds connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListLeadsResult::new);
    }
}
