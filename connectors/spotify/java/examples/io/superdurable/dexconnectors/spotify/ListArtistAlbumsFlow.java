// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.spotify.ListArtistAlbumsFlow.Request;
import io.superdurable.dexconnectors.spotify.SpotifySteps.ListArtistAlbumsResult;

import java.util.List;

/** Read Spotify listArtistAlbums once using the named project connection. */
public final class ListArtistAlbumsFlow implements Flow<Request> {
    /** Input for this catalog or playlist read. */
    public static final class Request {
        /** ArtistID is the 22-character Spotify artist identifier. */
        public String artistId;

        /** Market is an optional two-letter ISO country code. */
        public String market;

        /** IncludeGroups optionally filters album, single, appears_on, and compilation groups. */
        public List<String> includeGroups;

        /** Limit is 1 through 50; zero uses 20 albums. */
        public long limit;

        /** Offset is the zero-based page start. */
        public long offset;
    }

    private final QueryStep<
                    Request, ListArtistAlbumsInput, AlbumSummaryPage, ListArtistAlbumsResult>
            read;
    private final ReturnResult complete = new ReturnResult();

    /** Bind the typed Query when registering the Worker. */
    public ListArtistAlbumsFlow(Query<ListArtistAlbumsInput, AlbumSummaryPage> operation) {
        read =
                new QueryStep<
                        Request, ListArtistAlbumsInput, AlbumSummaryPage, ListArtistAlbumsResult>(
                        SpotifySteps.newListArtistAlbumsStep(
                                        "ListArtistAlbums",
                                        Request.class,
                                        new StepAnnotations(
                                                "spotify",
                                                "Spotify",
                                                "Read Spotify listArtistAlbums."),
                                        operation,
                                        new ConnectionRef("spotify", "spotify-playlist-reader"),
                                        input ->
                                                new ListArtistAlbumsInput(
                                                        input.artistId,
                                                        input.market,
                                                        input.includeGroups,
                                                        input.limit,
                                                        input.offset))
                                .branch("listed", ReturnResult.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaSpotifyListArtistAlbums";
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
    // dex:explanation text:"Return the Spotify listArtistAlbums result."
    public static final class ReturnResult implements Step<ListArtistAlbumsResult> {
        @Override
        public Class<ListArtistAlbumsResult> getInputType() {
            return ListArtistAlbumsResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListArtistAlbumsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
