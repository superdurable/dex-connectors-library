// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package bitbucket

import (
	"encoding/json"
	"net/http"
	"os"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo/webhooktrigger"
)

func TestRepositoryEventProjectionFixtures(t *testing.T) {
	const fixture = "testdata/repository_event_projection.json"
	type scenario struct {
		Name     string          `json:"name"`
		Key      string          `json:"key"`
		UUID     string          `json:"uuid"`
		Body     string          `json:"body"`
		Decision string          `json:"decision"`
		EventID  string          `json:"eventId,omitempty"`
		Payload  json.RawMessage `json:"payload,omitempty"`
	}
	data, err := os.ReadFile(fixture)
	require.NoError(t, err)
	var cases []scenario
	require.NoError(t, json.Unmarshal(data, &cases))
	require.NotEmpty(t, cases)
	for index := range cases {
		current := &cases[index]
		t.Run(current.Name, func(t *testing.T) {
			received := time.Date(2026, 1, 2, 3, 4, 5, 0, time.UTC)
			header := http.Header{}
			header.Set("X-Event-Key", current.Key)
			header.Set("X-Request-UUID", current.UUID)
			event, accepted, err := decodeRepositoryEventRequest(webhooktrigger.Request{Body: []byte(current.Body), Header: header, ReceivedAt: received})
			decision := "ignored"
			var payload json.RawMessage
			if err != nil {
				decision = "malformed"
			} else if accepted {
				decision = "accepted"
				require.Equal(t, received, event.OccurredAt)
				payload, err = json.Marshal(event.Payload)
				require.NoError(t, err)
			}
			require.Equal(t, current.Decision, decision)
			require.Equal(t, current.EventID, event.ID)
			if accepted {
				var expected RepositoryEvent
				require.NoError(t, json.Unmarshal(current.Payload, &expected))
				require.Equal(t, expected, event.Payload)
				require.JSONEq(t, string(current.Payload), string(payload))
			} else {
				require.Empty(t, current.Payload)
			}
		})
	}
}
