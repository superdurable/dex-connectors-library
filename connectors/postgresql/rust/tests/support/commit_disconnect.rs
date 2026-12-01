// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::{
    io::{self, Read, Write},
    net::{Shutdown, TcpListener, TcpStream},
    sync::atomic::{AtomicBool, Ordering},
    thread::{self, JoinHandle},
    time::Duration,
};

pub struct CommitDisconnect {
    port: u16,
    forwarding: JoinHandle<io::Result<()>>,
}

impl CommitDisconnect {
    pub fn start(database_port: u16, allow_retry: bool) -> Self {
        let listener = TcpListener::bind(("127.0.0.1", 0)).unwrap();
        let port = listener.local_addr().unwrap().port();
        let forwarding = thread::spawn(move || {
            let (client, _) = listener.accept()?;
            let server = TcpStream::connect(("127.0.0.1", database_port))?;
            for socket in [&client, &server] {
                socket.set_read_timeout(Some(Duration::from_secs(10)))?;
                socket.set_write_timeout(Some(Duration::from_secs(10)))?;
            }
            forward_through_commit(client, server)?;
            if allow_retry {
                let (client, _) = listener.accept()?;
                let server = TcpStream::connect(("127.0.0.1", database_port))?;
                forward_retry(client, server)?;
            }
            Ok(())
        });
        Self { port, forwarding }
    }

    pub fn port(&self) -> u16 {
        self.port
    }

    pub fn confirm_commit(self) {
        self.forwarding
            .join()
            .expect("fault relay thread")
            .expect("COMMIT acknowledgement");
    }
}

fn forward_through_commit(mut client: TcpStream, mut server: TcpStream) -> io::Result<()> {
    relay_packet(&mut client, &mut server, false)?;
    let suppress = AtomicBool::new(false);
    let mut backend = server.try_clone()?;
    let mut frontend = client.try_clone()?;
    thread::scope(|scope| {
        let response = scope.spawn(|| {
            loop {
                let packet = read_packet(&mut backend, true)?;
                if suppress.load(Ordering::Acquire) {
                    if packet[0] != b'C' || &packet[5..] != b"COMMIT\0" {
                        return Err(io::Error::other("backend did not confirm COMMIT"));
                    }
                    return frontend.shutdown(Shutdown::Both);
                }
                frontend.write_all(&packet)?;
            }
        });
        let forwarded = (|| {
            loop {
                let packet = read_packet(&mut client, true)?;
                let commit = packet[0] == b'Q' && &packet[5..] == b"COMMIT\0";
                if commit {
                    suppress.store(true, Ordering::Release);
                }
                server.write_all(&packet)?;
                if commit {
                    return Ok::<_, io::Error>(());
                }
            }
        })();
        if forwarded.is_err() {
            // Unblock the response relay when the client fails before COMMIT.
            let _ = server.shutdown(Shutdown::Both);
        }
        forwarded.and(response.join().expect("response relay thread"))
    })
}

fn forward_retry(mut client: TcpStream, mut server: TcpStream) -> io::Result<()> {
    let mut backend = server.try_clone()?;
    let mut frontend = client.try_clone()?;
    thread::scope(|scope| {
        let response = scope.spawn(|| -> io::Result<()> {
            io::copy(&mut backend, &mut frontend)?;
            frontend.shutdown(Shutdown::Write)
        });
        let request =
            io::copy(&mut client, &mut server).and_then(|_| server.shutdown(Shutdown::Write));
        request.and(response.join().expect("retry response relay thread"))
    })
}

fn relay_packet(reader: &mut TcpStream, writer: &mut TcpStream, typed: bool) -> io::Result<()> {
    writer.write_all(&read_packet(reader, typed)?)
}

fn read_packet(reader: &mut TcpStream, typed: bool) -> io::Result<Vec<u8>> {
    let prefix = usize::from(typed);
    let mut packet = vec![0; prefix + 4];
    reader.read_exact(&mut packet)?;
    let length = u32::from_be_bytes(packet[prefix..].try_into().unwrap()) as usize;
    if !(4..=16 << 20).contains(&length) {
        return Err(io::Error::other("invalid PostgreSQL fixture packet length"));
    }
    packet.resize(prefix + length, 0);
    reader.read_exact(&mut packet[prefix + 4..])?;
    Ok(packet)
}
