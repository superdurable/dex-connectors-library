// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package stripe_test

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"strings"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/connectors/stripe/go"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

func TestCheckoutWebhookLanguageConformance(t *testing.T) {
	contents, err := os.ReadFile("../../../conformance/connectors/stripe/checkout_webhooks.json")
	require.NoError(t, err)
	var cases []struct {
		Name, Body, Header         string
		Status                     int
		MaxBodyBytes               int64
		NoSecret                   bool
		EventTypes                 []string
		Payload, UnfilteredPayload json.RawMessage
	}
	require.NoError(t, json.Unmarshal(contents, &cases))
	require.NotEmpty(t, cases)
	for _, scenario := range cases {
		t.Run(scenario.Name, func(t *testing.T) {
			secret := "checkout-test-only"
			if scenario.NoSecret {
				secret = ""
			}
			credentials := sdkgo.StaticCredentialProvider[stripe.Credentials]{
				stripeConnection: {WebhookSecret: sdkgo.NewSecretString(secret)},
			}
			client, err := stripe.New(stripe.Config{WebhookMaxBodyBytes: scenario.MaxBodyBytes},
				credentials, stripe.WithClock(func() time.Time { return time.Unix(1700000000, 0) }))
			require.NoError(t, err)
			connection, err := stripe.NewConnection(client, stripeConnection)
			require.NoError(t, err)
			handler, err := connection.CheckoutSessionWebhookHandler()
			require.NoError(t, err)
			target, unfiltered := &recordingCheckoutTarget{}, &recordingCheckoutTarget{}
			ctx, cancel := context.WithCancel(context.Background())
			finished := make(chan error, 2)
			for _, config := range []stripe.CheckoutSessionUpdatedTriggerConfig{
				{Connection: connection, ConnectionName: stripeConnection.Name, BindingName: "checkout",
					Configuration: stripe.CheckoutSessionUpdatedTriggerConfiguration{EventTypes: scenario.EventTypes},
					Target:        target},
				{Connection: connection, ConnectionName: stripeConnection.Name, BindingName: "all-events", Target: unfiltered},
			} {
				runner := stripe.NewCheckoutSessionUpdatedTrigger(config)
				go func() { finished <- runner.Run(ctx) }()
			}
			defer func() {
				cancel()
				require.ErrorIs(t, <-finished, context.Canceled)
				require.ErrorIs(t, <-finished, context.Canceled)
			}()
			sources := handler.(interface{ RunningSourceCount() int })
			require.Eventually(t, func() bool { return sources.RunningSourceCount() == 2 }, time.Second, time.Millisecond)
			req := httptest.NewRequest(http.MethodPost, "/webhooks/stripe", strings.NewReader(scenario.Body))
			req.Header.Set("Stripe-Signature", scenario.Header)
			response := httptest.NewRecorder()
			handler.ServeHTTP(response, req)
			require.Equal(t, scenario.Status, response.Code)
			assertCheckoutWebhookPayload(t, target, scenario.Payload)
			allEventsPayload := scenario.UnfilteredPayload
			if allEventsPayload == nil {
				allEventsPayload = scenario.Payload
			}
			assertCheckoutWebhookPayload(t, unfiltered, allEventsPayload)
		})
	}
}

func assertCheckoutWebhookPayload(t *testing.T, target *recordingCheckoutTarget, expected json.RawMessage) {
	t.Helper()
	if expected == nil {
		require.Empty(t, target.calls())
		return
	}
	require.Eventually(t, func() bool { return len(target.calls()) == 2 }, time.Second, time.Millisecond)
	event := target.event()
	require.Equal(t, "evt_fixture", event.ID)
	require.Equal(t, int64(1700000000), event.OccurredAt.Unix())
	payload, err := json.Marshal(event.Payload)
	require.NoError(t, err)
	require.JSONEq(t, string(expected), string(payload))
}
