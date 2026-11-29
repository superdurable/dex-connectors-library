// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package gugudata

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
	credentials := Credentials{AppKey: sdkgo.NewSecretString(testAppKey)}
	config := Config{}
	if scenario.Name == "segmentText-oversize" {
		config.MaxResponseBytes = 8
	}
	if scenario.Name == "segmentText-missing-credentials" {
		credentials = Credentials{}
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{testConnection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"segmentText": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.SegmentText(), testConnection),
	}}
}
