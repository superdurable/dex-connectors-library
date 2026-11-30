// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package mailgun

import (
	"crypto/tls"
	"net/http/httptrace"
	"sync"
)

// An absent trace cannot establish whether Mailgun received the message.
type dispatchObservation struct {
	mutex                 sync.Mutex
	hasConnectionFailure  bool
	hasObtainedConnection bool
}

func (observation *dispatchObservation) clientTrace() *httptrace.ClientTrace {
	return &httptrace.ClientTrace{
		DNSDone: func(info httptrace.DNSDoneInfo) {
			if info.Err != nil {
				observation.recordConnectionFailure()
			}
		},
		ConnectDone: func(_ string, _ string, err error) {
			if err != nil {
				observation.recordConnectionFailure()
			}
		},
		TLSHandshakeDone: func(_ tls.ConnectionState, err error) {
			if err != nil {
				observation.recordConnectionFailure()
			}
		},
		GotConn: func(httptrace.GotConnInfo) {
			observation.mutex.Lock()
			observation.hasObtainedConnection = true
			observation.mutex.Unlock()
		},
	}
}

func (observation *dispatchObservation) recordConnectionFailure() {
	observation.mutex.Lock()
	observation.hasConnectionFailure = true
	observation.mutex.Unlock()
}

func (observation *dispatchObservation) isProvablyUndispatched() bool {
	observation.mutex.Lock()
	defer observation.mutex.Unlock()
	return observation.hasConnectionFailure && !observation.hasObtainedConnection
}
