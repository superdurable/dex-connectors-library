// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.instagrambusiness;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for InstagramBusiness. */
public final class InstagramSteps {
    private InstagramSteps() {}

    /** Concrete Dex Step input for a GetAccount result. */
    public static final class GetAccountResult extends QueryResult<InstagramAccount> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetAccountResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InstagramAccount value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetAccount query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetAccountInput, InstagramAccount, GetAccountResult>
                    newGetAccountStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetAccountInput, InstagramAccount> operation,
                            ConnectionRef connection,
                            Function<I, GetAccountInput> mapInput) {
        if (!"instagram-business".equals(connection.getProvider())) {
            throw new IllegalArgumentException("InstagramBusiness connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetAccountResult::new);
    }

    /** Concrete Dex Step input for a GetMedia result. */
    public static final class GetMediaResult extends QueryResult<InstagramMedia> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetMediaResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") InstagramMedia value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetMedia query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetMediaInput, InstagramMedia, GetMediaResult>
                    newGetMediaStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetMediaInput, InstagramMedia> operation,
                            ConnectionRef connection,
                            Function<I, GetMediaInput> mapInput) {
        if (!"instagram-business".equals(connection.getProvider())) {
            throw new IllegalArgumentException("InstagramBusiness connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetMediaResult::new);
    }

    /** Concrete Dex Step input for a ListMedia result. */
    public static final class ListMediaResult extends QueryResult<MediaListPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListMediaResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") MediaListPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListMedia query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListMediaInput, MediaListPage, ListMediaResult>
                    newListMediaStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListMediaInput, MediaListPage> operation,
                            ConnectionRef connection,
                            Function<I, ListMediaInput> mapInput) {
        if (!"instagram-business".equals(connection.getProvider())) {
            throw new IllegalArgumentException("InstagramBusiness connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListMediaResult::new);
    }
}
