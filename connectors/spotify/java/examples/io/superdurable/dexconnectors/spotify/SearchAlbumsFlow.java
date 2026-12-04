// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.spotify.SearchAlbumsFlow.Request;
import io.superdurable.dexconnectors.spotify.SpotifySteps.SearchAlbumsResult;

/** Read Spotify searchAlbums once using the named project connection. */
public final class SearchAlbumsFlow implements Flow<Request> {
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

    private final QueryStep<Request, SearchAlbumsInput, AlbumSummaryPage, SearchAlbumsResult> read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public SearchAlbumsFlow(Query<SearchAlbumsInput, AlbumSummaryPage> operation) {
        read =
                new QueryStep<Request, SearchAlbumsInput, AlbumSummaryPage, SearchAlbumsResult>(
                        SpotifySteps.newSearchAlbumsStep(
                                        "SearchAlbums",
                                        Request.class,
                                        new StepAnnotations(
                                                "spotify", "Spotify", "Read Spotify searchAlbums."),
                                        operation,
                                        new ConnectionRef("spotify", "spotify-playlist-reader"),
                                        input ->
                                                new SearchAlbumsInput(
                                                        input.query,
                                                        input.market,
                                                        input.limit,
                                                        input.offset))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSpotifySearchAlbums";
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
    // dex:explanation text:"Return the Spotify searchAlbums result."
    public static final class ReturnResult implements Step<SearchAlbumsResult> {
        @Override
        public Class<SearchAlbumsResult> getInputType() {
            return SearchAlbumsResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchAlbumsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
