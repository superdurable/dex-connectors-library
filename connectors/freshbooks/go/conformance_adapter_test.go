// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package freshbooks

import (
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	reference := sdkgo.ConnectionRef{Provider: "freshbooks", Name: "freshbooks"}
	credentials := Credentials{
		OAuthClientID: "synthetic-client-id", OAuthClientSecret: sdkgo.NewSecretString("synthetic-client-secret"),
		AccessToken: sdkgo.NewSecretString("test-freshbooks-token"), RefreshToken: sdkgo.NewSecretString("synthetic-refresh-token"),
	}
	config := Config{BaseURL: endpoint, RedirectURI: "https://dex.example/callback"}
	if scenario.Name == "listInvoices-oversized" {
		config.MaxResponseBytes = 16
	}
	if scenario.Name == "getInvoice-missing-token" {
		credentials.AccessToken = sdkgo.NewSecretString("")
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{reference: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getInvoice":   newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GetInvoice(), reference),
		"listInvoices": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.ListInvoices(), reference),
	}}
}
