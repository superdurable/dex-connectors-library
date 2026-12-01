// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Netlify. */
public final class NetlifySteps {
    private NetlifySteps() {}

    /** Concrete Dex Step input for a ListSites result. */
    public static final class ListSitesResult extends QueryResult<SitesPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListSitesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SitesPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListSites query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListSitesInput, SitesPage, ListSitesResult> newListSitesStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<ListSitesInput, SitesPage> operation,
                    ConnectionRef connection,
                    Function<I, ListSitesInput> mapInput) {
        if (!"netlify".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Netlify connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListSitesResult::new);
    }

    /** Concrete Dex Step input for a ListDeploys result. */
    public static final class ListDeploysResult extends QueryResult<DeploysPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListDeploysResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeploysPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListDeploys query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListDeploysInput, DeploysPage, ListDeploysResult>
                    newListDeploysStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListDeploysInput, DeploysPage> operation,
                            ConnectionRef connection,
                            Function<I, ListDeploysInput> mapInput) {
        if (!"netlify".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Netlify connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListDeploysResult::new);
    }

    /** Concrete Dex Step input for a GetSite result. */
    public static final class GetSiteResult extends QueryResult<Site> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetSiteResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Site value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetSite query to a named connection and configure its branch targets. */
    public static <I> QueryStep.ConfigBuilder<I, GetSiteInput, Site, GetSiteResult> newGetSiteStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<GetSiteInput, Site> operation,
            ConnectionRef connection,
            Function<I, GetSiteInput> mapInput) {
        if (!"netlify".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Netlify connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetSiteResult::new);
    }

    /** Concrete Dex Step input for a GetDeploy result. */
    public static final class GetDeployResult extends QueryResult<Deploy> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetDeployResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Deploy value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetDeploy query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetDeployInput, Deploy, GetDeployResult> newGetDeployStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetDeployInput, Deploy> operation,
                    ConnectionRef connection,
                    Function<I, GetDeployInput> mapInput) {
        if (!"netlify".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Netlify connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetDeployResult::new);
    }

    /** Concrete Dex Step input for a DeleteSite result. */
    public static final class DeleteSiteResult extends MutationResult<DeletedSite> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public DeleteSiteResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DeletedSite value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the DeleteSite mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, DeleteSiteInput, DeletedSite, DeleteSiteResult>
                    newDeleteSiteStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<DeleteSiteInput, DeletedSite> operation,
                            ConnectionRef connection,
                            Function<I, DeleteSiteInput> mapInput) {
        if (!"netlify".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Netlify connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                DeleteSiteResult::new);
    }

    /** Concrete Dex Step input for a CancelDeploy result. */
    public static final class CancelDeployResult extends MutationResult<Deploy> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public CancelDeployResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Deploy value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the CancelDeploy mutation to a named connection and configure its branch targets. */
    public static <I>
            MutationStep.ConfigBuilder<I, CancelDeployInput, Deploy, CancelDeployResult>
                    newCancelDeployStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Mutation<CancelDeployInput, Deploy> operation,
                            ConnectionRef connection,
                            Function<I, CancelDeployInput> mapInput) {
        if (!"netlify".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Netlify connection provider is invalid");
        }
        return MutationStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                CancelDeployResult::new);
    }
}
