// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package klaviyo

import (
	"net/http"
	"strings"
	"testing"

	"github.com/stretchr/testify/require"

	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = "/api"
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	config := Config{BaseURL: endpoint}
	if strings.HasSuffix(scenario.Name, "-smallLimit") {
		config.MaxResponseBytes = 16
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{
		testConnection: {PrivateAPIKey: sdkgo.NewSecretString("pk_test_key")},
	})
	require.NoError(t, err)
	client.httpClient = transport
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"getProfile":   newConformanceQueryInvocation(t, scenario.Input, providerContext{}, client.GetProfile(), testConnection),
		"listProfiles": newConformanceQueryInvocation(t, scenario.Input, providerContext{}, client.ListProfiles(), testConnection),
		"createEvent":  newConformanceMutationInvocation(t, scenario.Input, providerContext{}, client.CreateEvent(), testConnection, scenario.CallID),
	}}
}
