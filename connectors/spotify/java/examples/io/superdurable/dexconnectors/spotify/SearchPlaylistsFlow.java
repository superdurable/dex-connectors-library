// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.spotify.SearchPlaylistsFlow.Request;
import io.superdurable.dexconnectors.spotify.SpotifySteps.SearchPlaylistsResult;

/** Read Spotify searchPlaylists once using the named project connection. */
public final class SearchPlaylistsFlow implements Flow<Request> {
    /** Input for this catalog or playlist read. */
    public static final class Request {
        /** Query is nonempty search text; do not place secrets in it. */
        public String query;

        /**
         * Market is an optional two-letter ISO country code; blank uses the authorized user's
         * country.
         */
        public String market;

        /** Limit is 1 through 10 in current Spotify development mode; zero uses 10. */
        public long limit;

        /** Offset is the zero-based starting playlist position. */
        public long offset;
    }

    private final QueryStep<
                    Request, SearchPlaylistsInput, PlaylistSummaryPage, SearchPlaylistsResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public SearchPlaylistsFlow(Query<SearchPlaylistsInput, PlaylistSummaryPage> operation) {
        read =
                new QueryStep<
                        Request, SearchPlaylistsInput, PlaylistSummaryPage, SearchPlaylistsResult>(
                        SpotifySteps.newSearchPlaylistsStep(
                                        "SearchPlaylists",
                                        Request.class,
                                        new StepAnnotations(
                                                "spotify",
                                                "Spotify",
                                                "Read Spotify searchPlaylists."),
                                        operation,
                                        new ConnectionRef("spotify", "spotify-playlist-reader"),
                                        input ->
                                                new SearchPlaylistsInput(
                                                        input.query,
                                                        input.market,
                                                        input.limit,
                                                        input.offset))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSpotifySearchPlaylists";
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
    // dex:explanation text:"Return the Spotify searchPlaylists result."
    public static final class ReturnResult implements Step<SearchPlaylistsResult> {
        @Override
        public Class<SearchPlaylistsResult> getInputType() {
            return SearchPlaylistsResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchPlaylistsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
