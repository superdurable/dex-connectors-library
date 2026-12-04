// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package baidumaps

import (
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	key := testAccessKey
	if scenario.Name == "geocodeAddress-credential-unavailable" {
		key = ""
	}
	client, err := New(Config{BaseURL: endpoint}, sdkgo.StaticCredentialProvider[Credentials]{
		testConnection: {AccessKey: sdkgo.NewSecretString(key)},
	}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"geocodeAddress": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.GeocodeAddress(), testConnection),
	}}
}
