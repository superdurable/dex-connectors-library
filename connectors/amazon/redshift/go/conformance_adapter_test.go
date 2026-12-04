// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package redshift

import (
	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"net/http"
	"testing"
	"time"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

type redshiftConformanceContext struct {
	queryContext
	attempt int32
}

func (context *redshiftConformanceContext) Attempt() int32 { return context.attempt }

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	reference := sdkgo.ConnectionRef{Provider: "amazon-redshift", Name: "amazon-redshift"}
	credentials := Credentials{AccessKeyID: sdkgo.NewSecretString("AKIAREDSHIFTCONNECTOR"), SecretAccessKey: sdkgo.NewSecretString("redshift-test-secret"), SessionToken: sdkgo.NewSecretString("")}
	client, err := New(Config{Endpoint: endpoint, Region: "eu-west-1"}, sdkgo.StaticCredentialProvider[Credentials]{reference: credentials}, WithHTTPClient(transport), signingTimeOption{now: func() time.Time { return time.Date(2026, 10, 30, 0, 0, 0, 0, time.UTC) }})
	require.NoError(t, err)
	context := &redshiftConformanceContext{attempt: 1}
	return &conformanceMappedInvoker{t: t, scenario: scenario, before: func(attempt int) {
		context.attempt = int32(attempt)
	}, actions: map[string]conformanceOperationInvocation{
		"getStatementResult": newConformanceQueryInvocation(t, scenario.Input, context, client.GetStatementResult(), reference),
		"executeStatement":   newConformanceMutationInvocation(t, scenario.Input, context, client.ExecuteStatement(), reference, scenario.CallID),
		"describeStatement":  newConformanceQueryInvocation(t, scenario.Input, context, client.DescribeStatement(), reference),
		"listStatements":     newConformanceQueryInvocation(t, scenario.Input, context, client.ListStatements(), reference),
		"cancelStatement":    newConformanceMutationInvocation(t, scenario.Input, context, client.CancelStatement(), reference, scenario.CallID),
	}}
}
