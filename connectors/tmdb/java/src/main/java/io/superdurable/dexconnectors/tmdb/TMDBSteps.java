// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for TMDB. */
public final class TMDBSteps {
    private TMDBSteps() {}

    /** Concrete Dex Step input for a SearchMovies result. */
    public static final class SearchMoviesResult extends QueryResult<MoviePage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SearchMoviesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") MoviePage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the SearchMovies query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, SearchMoviesInput, MoviePage, SearchMoviesResult>
                    newSearchMoviesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchMoviesInput, MoviePage> operation,
                            ConnectionRef connection,
                            Function<I, SearchMoviesInput> mapInput) {
        if (!"tmdb".equals(connection.getProvider())) {
            throw new IllegalArgumentException("TMDB connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SearchMoviesResult::new);
    }

    /** Concrete Dex Step input for a GetMovie result. */
    public static final class GetMovieResult extends QueryResult<Movie> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetMovieResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Movie value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetMovie query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetMovieInput, Movie, GetMovieResult> newGetMovieStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetMovieInput, Movie> operation,
                    ConnectionRef connection,
                    Function<I, GetMovieInput> mapInput) {
        if (!"tmdb".equals(connection.getProvider())) {
            throw new IllegalArgumentException("TMDB connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetMovieResult::new);
    }

    /** Concrete Dex Step input for a SearchTV result. */
    public static final class SearchTVResult extends QueryResult<TVPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SearchTVResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TVPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the SearchTV query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, SearchTVInput, TVPage, SearchTVResult> newSearchTVStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<SearchTVInput, TVPage> operation,
                    ConnectionRef connection,
                    Function<I, SearchTVInput> mapInput) {
        if (!"tmdb".equals(connection.getProvider())) {
            throw new IllegalArgumentException("TMDB connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SearchTVResult::new);
    }

    /** Concrete Dex Step input for a GetTV result. */
    public static final class GetTVResult extends QueryResult<TVSeries> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetTVResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TVSeries value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetTV query to a named connection and configure its branch targets. */
    public static <I> QueryStep.ConfigBuilder<I, GetTVInput, TVSeries, GetTVResult> newGetTVStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<GetTVInput, TVSeries> operation,
            ConnectionRef connection,
            Function<I, GetTVInput> mapInput) {
        if (!"tmdb".equals(connection.getProvider())) {
            throw new IllegalArgumentException("TMDB connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTVResult::new);
    }

    /** Concrete Dex Step input for a SearchPeople result. */
    public static final class SearchPeopleResult extends QueryResult<PeoplePage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SearchPeopleResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") PeoplePage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the SearchPeople query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, SearchPeopleInput, PeoplePage, SearchPeopleResult>
                    newSearchPeopleStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchPeopleInput, PeoplePage> operation,
                            ConnectionRef connection,
                            Function<I, SearchPeopleInput> mapInput) {
        if (!"tmdb".equals(connection.getProvider())) {
            throw new IllegalArgumentException("TMDB connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SearchPeopleResult::new);
    }

    /** Concrete Dex Step input for a GetPerson result. */
    public static final class GetPersonResult extends QueryResult<Person> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetPersonResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Person value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetPerson query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetPersonInput, Person, GetPersonResult> newGetPersonStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetPersonInput, Person> operation,
                    ConnectionRef connection,
                    Function<I, GetPersonInput> mapInput) {
        if (!"tmdb".equals(connection.getProvider())) {
            throw new IllegalArgumentException("TMDB connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetPersonResult::new);
    }
}
