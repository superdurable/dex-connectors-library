// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.spotify.SearchArtistsFlow.Request;
import io.superdurable.dexconnectors.spotify.SpotifySteps.SearchArtistsResult;

/** Read Spotify searchArtists once using the named project connection. */
public final class SearchArtistsFlow implements Flow<Request> {
    /** Input for this catalog or playlist read. */
    public static final class Request {
        /** Query is nonempty search text, with no secrets. */
        public String query;

        /** Market is an optional two-letter ISO country code. */
        public String market;

        /** Limit is 1 through 10 in current Spotify development mode; zero uses 10. */
        public long limit;

        /** Offset is the zero-based page start. */
        public long offset;
    }

    private final QueryStep<Request, SearchArtistsInput, ArtistSummaryPage, SearchArtistsResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public SearchArtistsFlow(Query<SearchArtistsInput, ArtistSummaryPage> operation) {
        read =
                new QueryStep<Request, SearchArtistsInput, ArtistSummaryPage, SearchArtistsResult>(
                        SpotifySteps.newSearchArtistsStep(
                                        "SearchArtists",
                                        Request.class,
                                        new StepAnnotations(
                                                "spotify",
                                                "Spotify",
                                                "Read Spotify searchArtists."),
                                        operation,
                                        new ConnectionRef("spotify", "spotify-playlist-reader"),
                                        input ->
                                                new SearchArtistsInput(
                                                        input.query,
                                                        input.market,
                                                        input.limit,
                                                        input.offset))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSpotifySearchArtists";
    }

    @Override
    public StepList<Request> getSteps() {
        return StepList.startStep(read).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:spotify group-label:"Spotify"
    // dex:explanation text:"Return the Spotify searchArtists result."
    public static final class ReturnResult implements Step<SearchArtistsResult> {
        @Override
        public Class<SearchArtistsResult> getInputType() {
            return SearchArtistsResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchArtistsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
