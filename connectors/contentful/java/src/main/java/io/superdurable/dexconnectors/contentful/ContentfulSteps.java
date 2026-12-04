// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Contentful. */
public final class ContentfulSteps {
    private ContentfulSteps() {}

    /** Concrete Dex Step input for a GetEntry result. */
    public static final class GetEntryResult extends QueryResult<GetEntryOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetEntryResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetEntryOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetEntry query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetEntryInput, GetEntryOutput, GetEntryResult>
                    newGetEntryStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetEntryInput, GetEntryOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetEntryInput> mapInput) {
        if (!"contentful".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Contentful connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetEntryResult::new);
    }

    /** Concrete Dex Step input for a ListEntries result. */
    public static final class ListEntriesResult extends QueryResult<ListEntriesOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListEntriesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListEntriesOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListEntries query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListEntriesInput, ListEntriesOutput, ListEntriesResult>
                    newListEntriesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListEntriesInput, ListEntriesOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListEntriesInput> mapInput) {
        if (!"contentful".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Contentful connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListEntriesResult::new);
    }

    /** Concrete Dex Step input for a GetAsset result. */
    public static final class GetAssetResult extends QueryResult<ContentfulReadOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetAssetResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContentfulReadOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetAsset query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetAssetInput, ContentfulReadOutput, GetAssetResult>
                    newGetAssetStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetAssetInput, ContentfulReadOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetAssetInput> mapInput) {
        if (!"contentful".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Contentful connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetAssetResult::new);
    }

    /** Concrete Dex Step input for a ListAssets result. */
    public static final class ListAssetsResult extends QueryResult<ContentfulReadOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListAssetsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContentfulReadOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListAssets query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ContentfulPageInput, ContentfulReadOutput, ListAssetsResult>
                    newListAssetsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ContentfulPageInput, ContentfulReadOutput> operation,
                            ConnectionRef connection,
                            Function<I, ContentfulPageInput> mapInput) {
        if (!"contentful".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Contentful connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListAssetsResult::new);
    }

    /** Concrete Dex Step input for a GetContentType result. */
    public static final class GetContentTypeResult extends QueryResult<ContentfulReadOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetContentTypeResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContentfulReadOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetContentType query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, GetContentTypeInput, ContentfulReadOutput, GetContentTypeResult>
                    newGetContentTypeStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetContentTypeInput, ContentfulReadOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetContentTypeInput> mapInput) {
        if (!"contentful".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Contentful connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetContentTypeResult::new);
    }

    /** Concrete Dex Step input for a ListContentTypes result. */
    public static final class ListContentTypesResult extends QueryResult<ContentfulReadOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListContentTypesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContentfulReadOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListContentTypes query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ContentfulPageInput, ContentfulReadOutput, ListContentTypesResult>
                    newListContentTypesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ContentfulPageInput, ContentfulReadOutput> operation,
                            ConnectionRef connection,
                            Function<I, ContentfulPageInput> mapInput) {
        if (!"contentful".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Contentful connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListContentTypesResult::new);
    }

    /** Concrete Dex Step input for a GetSpace result. */
    public static final class GetSpaceResult extends QueryResult<ContentfulReadOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetSpaceResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContentfulReadOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetSpace query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetSpaceInput, ContentfulReadOutput, GetSpaceResult>
                    newGetSpaceStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetSpaceInput, ContentfulReadOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetSpaceInput> mapInput) {
        if (!"contentful".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Contentful connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetSpaceResult::new);
    }

    /** Concrete Dex Step input for a ListLocales result. */
    public static final class ListLocalesResult extends QueryResult<ContentfulReadOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListLocalesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ContentfulReadOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListLocales query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ContentfulPageInput, ContentfulReadOutput, ListLocalesResult>
                    newListLocalesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ContentfulPageInput, ContentfulReadOutput> operation,
                            ConnectionRef connection,
                            Function<I, ContentfulPageInput> mapInput) {
        if (!"contentful".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Contentful connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListLocalesResult::new);
    }
}
