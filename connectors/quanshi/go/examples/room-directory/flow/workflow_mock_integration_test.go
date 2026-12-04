//go:build integration

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package roomcatalog

import (
	"context"
	"errors"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/quanshi/go"
	"github.com/superdurable/dex-connectors-library/connectors/quanshi/go/quanshimock"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex/blob-cache-go/blobcache"
	"github.com/superdurable/dex/sdk-go/dex"
)

func TestRoomCatalogUsesDefaultMockWithRealDex(t *testing.T) {
	mock := quanshimock.New(t, ConnectionName)
	result := runRoomCatalog(t, mock.Connection())
	require.Equal(t, dex.FlowCompleted, result.Status, result.ErrorMessage)
	var output quanshi.ListRoomsOutput
	require.NoError(t, result.DecodeSingleOutput(&output))
	require.Equal(t, []quanshi.RoomSummary{{ID: 10935, Name: "Example Room", Capacity: 20, Status: 1}}, output.Rooms)
	require.Len(t, mock.ListRooms().Calls(), 1)
}

func TestRoomCatalogDiscardsEchoedTokenWithRealDex(t *testing.T) {
	reference := sdkgo.ConnectionRef{Provider: "quanshi", Name: ConnectionName}
	credentials := sdkgo.StaticCredentialProvider[quanshi.Credentials]{reference: {AppID: sdkgo.NewSecretString("fixture-application"), AppSecret: sdkgo.NewSecretString("fixture-secret")}}
	client, err := quanshi.New(quanshi.Config{}, credentials, quanshi.WithHTTPClient(&http.Client{Transport: echoedRoomTokenTransport{}}))
	require.NoError(t, err)
	connection, err := quanshi.NewConnection(client, reference)
	require.NoError(t, err)
	result := runRoomCatalog(t, connection)
	require.Equal(t, dex.FlowFailed, result.Status)
	require.Contains(t, result.ErrorMessage, "invalidResponse")
	require.NotContains(t, result.ErrorMessage, "fixture-room-token")
}

type echoedRoomTokenTransport struct{}

func (echoedRoomTokenTransport) RoundTrip(request *http.Request) (*http.Response, error) {
	var body string
	switch request.URL.Path {
	case "/eventopenapi/token/v2/create":
		body = `{"code":200,"data":{"token":"fixture-room-token","userId":123}}`
	case "/confopenapi/room/list":
		body = `{"status":0,"result":{"room":[{"roomId":1,"roomName":"Room fixture-room-token","roomStatus":0}]}}`
	default:
		return nil, errors.New("unexpected Quanshi fixture route")
	}
	return &http.Response{StatusCode: http.StatusOK, Header: make(http.Header), Body: io.NopCloser(strings.NewReader(body)), Request: request}, nil
}

func runRoomCatalog(t *testing.T, connection quanshi.Connection) dex.FlowResult {
	t.Helper()
	flow := NewFlow(connection)
	registry, err := dex.NewRegistry([]dex.Flow{flow})
	require.NoError(t, err)
	cache, err := blobcache.New(&blobcache.Config{Dir: filepath.Join(t.TempDir(), "blobs"), MaxBytes: 64 << 20})
	require.NoError(t, err)
	serverAddress := os.Getenv("DEX_FLOW_SERVICE_ADDRESS")
	if serverAddress == "" {
		serverAddress = "127.0.0.1:10361"
	}
	worker, err := dex.NewWorker(registry, cache, dex.WorkerOptions{FlowServiceAddress: serverAddress})
	require.NoError(t, err)
	client, err := dex.NewClient(registry, cache, dex.ClientOptions{FlowServiceAddress: serverAddress})
	require.NoError(t, err)
	workerResult := make(chan error, 1)
	go func() { workerResult <- worker.Start() }()
	t.Cleanup(func() {
		stopCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		require.NoError(t, errors.Join(worker.Stop(stopCtx), <-workerResult, client.Close(), cache.Close()))
	})
	ctx, cancel := context.WithTimeout(context.Background(), time.Minute)
	defer cancel()
	require.NoError(t, worker.WaitPullRegistered(ctx))
	flowID := "quanshi-room-directory-mock-" + strconv.FormatInt(time.Now().UnixNano(), 10)
	_, err = client.StartFlow(ctx, flow, flowID, quanshi.ListRoomsInput{}, dex.StartFlowOptions{})
	require.NoError(t, err)
	result, err := client.WaitForFlow(ctx, flowID, dex.WaitForFlowOptions{NeedsResults: true})
	require.NoError(t, err)
	return result
}
