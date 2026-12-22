use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::thread;

fn handle(mut stream: TcpStream) {
    let mut buffer = [0; 256];
    let read = stream.read(&mut buffer).unwrap_or(0);
    let request = String::from_utf8_lossy(&buffer[..read]).to_string();
    let first = request.lines().next().unwrap_or("").to_string();
    let body = if first.starts_with("GET /hello ") {
        "hello"
    } else {
        "home"
    };
    let reply = format!(
        "HTTP/1.1 200 OK\r\nContent-Length: {}\r\n\r\n{body}",
        body.len()
    );
    let _ = stream.write_all(reply.as_bytes());
}

fn main() {
    let listener = TcpListener::bind("127.0.0.1:0").expect("bind");
    let address = listener.local_addr().expect("address");
    println!("listening on {}", address.ip());

    let client = thread::spawn(move || {
        let mut stream = TcpStream::connect(address).expect("connect");
        stream
            .write_all(b"GET /hello HTTP/1.1\r\n\r\n")
            .expect("write");
        let mut reply = String::new();
        stream.read_to_string(&mut reply).expect("read");
        reply
    });

    if let Ok((stream, _)) = listener.accept() {
        handle(stream);
    }

    let reply = client.join().expect("client");
    println!("first line: {}", reply.lines().next().unwrap_or(""));
    println!("body: {}", reply.split("\r\n\r\n").nth(1).unwrap_or(""));
}
