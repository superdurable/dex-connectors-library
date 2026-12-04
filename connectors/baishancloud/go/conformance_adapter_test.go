// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package baishancloud

import (
	"net/http"
	"strings"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	config := Config{BaseURL: endpoint}
	if strings.HasSuffix(scenario.Name, "-oversized") {
		config.MaxResponseBytes = 16
	}
	token := "secretToken"
	switch scenario.Name {
	case "describeDomain-bad-token":
		token = "bad token"
	case "describeDomain-reserved-token":
		token = "x+&%/#"
	}
	client, err := New(config, sdkgo.StaticCredentialProvider[Credentials]{
		testConnection: {Token: sdkgo.NewSecretString(token)},
	}, WithHTTPClient(transport))
	require.NoError(t, err)
	return &conformanceMappedInvoker{t: t, scenario: scenario, actions: map[string]conformanceOperationInvocation{
		"describeDomain": newConformanceQueryInvocation(t, scenario.Input, queryContext{}, client.DescribeDomain(), testConnection),
	}}
}
