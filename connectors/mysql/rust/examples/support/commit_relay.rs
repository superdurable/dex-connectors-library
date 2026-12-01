// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::{
    io::{self, Read, Write},
    net::{Shutdown, TcpListener, TcpStream},
    sync::{
        atomic::{AtomicBool, Ordering},
        mpsc,
    },
    thread::{self, JoinHandle},
    time::Duration,
};

#[derive(Clone, Copy)]
pub enum Fault {
    DropReply,
    #[allow(dead_code)]
    RollbackThenReject,
}

pub struct CommitRelay {
    port: u16,
    forwarding: JoinHandle<()>,
    outcome: mpsc::Receiver<io::Result<()>>,
}

impl CommitRelay {
    pub fn start(database_port: u16, fault: Fault, retry: bool) -> io::Result<Self> {
        let listener = TcpListener::bind(("127.0.0.1", 0))?;
        let port = listener.local_addr()?.port();
        let (reported, outcome) = mpsc::sync_channel(1);
        let forwarding = thread::spawn(move || {
            let result = (|| {
                relay_connection(listener.accept()?.0, database_port, Some(fault))?;
                if retry {
                    relay_connection(listener.accept()?.0, database_port, None)?;
                }
                Ok(())
            })();
            let _ = reported.send(result);
        });
        Ok(Self {
            port,
            forwarding,
            outcome,
        })
    }

    pub fn port(&self) -> u16 {
        self.port
    }

    pub fn confirm(self) -> io::Result<()> {
        let result = self
            .outcome
            .recv_timeout(Duration::from_secs(12))
            .map_err(|error| {
                io::Error::other(format!(
                    "MySQL fixture relay did not confirm COMMIT: {error}"
                ))
            })?;
        self.forwarding.join().expect("MySQL fixture relay thread");
        result
    }
}

fn relay_connection(
    mut client: TcpStream,
    database_port: u16,
    fault: Option<Fault>,
) -> io::Result<()> {
    let mut server = TcpStream::connect(("127.0.0.1", database_port))?;
    for socket in [&client, &server] {
        socket.set_read_timeout(Some(Duration::from_secs(10)))?;
        socket.set_write_timeout(Some(Duration::from_secs(10)))?;
    }
    let mut backend = server.try_clone()?;
    let mut frontend = client.try_clone()?;
    let awaiting_commit = AtomicBool::new(false);
    thread::scope(|scope| {
        let replies = scope.spawn(|| {
            loop {
                let packet = read_packet(&mut backend)?;
                if awaiting_commit.load(Ordering::Acquire) {
                    if packet.get(4) != Some(&0) {
                        return Err(io::Error::other(
                            "MySQL did not acknowledge the relay transaction command",
                        ));
                    }
                    match fault {
                        Some(Fault::DropReply) => frontend.shutdown(Shutdown::Both)?,
                        Some(Fault::RollbackThenReject) => {
                            // ER_LOCK_DEADLOCK and SQLSTATE 40001 after the server confirmed ROLLBACK.
                            frontend.write_all(&[
                                9, 0, 0, packet[3], 0xff, 0xbd, 4, b'#', b'4', b'0', b'0', b'0',
                                b'1',
                            ])?;
                        }
                        None => frontend.write_all(&packet)?,
                    }
                    return Ok(());
                }
                frontend.write_all(&packet)?;
            }
        });
        let sent = (|| {
            loop {
                let packet = read_packet(&mut client)?;
                let commit = packet.get(3..5) == Some(&[0, 3])
                    && packet[5..].eq_ignore_ascii_case(b"COMMIT");
                if !commit {
                    server.write_all(&packet)?;
                    continue;
                }
                awaiting_commit.store(true, Ordering::Release);
                if matches!(fault, Some(Fault::RollbackThenReject)) {
                    server.write_all(b"\x09\x00\x00\x00\x03ROLLBACK")?;
                } else {
                    server.write_all(&packet)?;
                }
                return Ok(());
            }
        })();
        if sent.is_err() {
            // Wake the reply reader when the connection fails before COMMIT.
            let _ = server.shutdown(Shutdown::Both);
        }
        sent.and(replies.join().expect("MySQL fixture reply thread"))
    })
}

fn read_packet(socket: &mut TcpStream) -> io::Result<Vec<u8>> {
    let mut header = [0u8; 4];
    socket.read_exact(&mut header)?;
    let length =
        usize::from(header[0]) | usize::from(header[1]) << 8 | usize::from(header[2]) << 16;
    let mut packet = header.to_vec();
    packet.resize(4 + length, 0);
    socket.read_exact(&mut packet[4..])?;
    Ok(packet)
}
