// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package asana

import (
	"encoding/json"
	"os"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
)

func TestTaskEventLanguageRecordings(t *testing.T) {
	contents, err := os.ReadFile("../../../conformance/connectors/asana/task-changed.json")
	require.NoError(t, err)
	var recording struct {
		ProjectID string
		Cases     []struct {
			Name          string
			RequestedSync string
			ProviderPage  string
			Events        json.RawMessage
		}
	}
	require.NoError(t, json.Unmarshal(contents, &recording))
	require.NotEmpty(t, recording.Cases)
	fetcher := &taskEventFetcher{projectID: recording.ProjectID, client: &Client{now: func() time.Time { return time.Unix(0, 0).UTC() }}}
	for _, scenario := range recording.Cases {
		t.Run(scenario.Name, func(t *testing.T) {
			var page asanaEventPage
			require.NoError(t, json.Unmarshal([]byte(scenario.ProviderPage), &page))
			events, err := fetcher.convertEvents(scenario.RequestedSync, page.Data)
			require.NoError(t, err)
			encoded, err := json.Marshal(events)
			require.NoError(t, err)
			require.JSONEq(t, string(scenario.Events), string(encoded))
		})
	}
}
