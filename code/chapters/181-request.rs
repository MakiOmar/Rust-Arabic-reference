struct Request {
    method: String,
    path: String,
}

fn parse(raw: &str) -> Option<Request> {
    let line = raw.lines().next()?;
    let mut parts = line.split_whitespace();
    let method = parts.next()?.to_string();
    let path = parts.next()?.to_string();
    let version = parts.next()?;
    if !version.starts_with("HTTP/") {
        return None;
    }
    Some(Request { method, path })
}

fn response(path: &str) -> String {
    match path {
        "/" => String::from("HTTP/1.1 200 OK\r\n\r\nhome"),
        "/hello" => String::from("HTTP/1.1 200 OK\r\n\r\nhello"),
        _ => String::from("HTTP/1.1 404 NOT FOUND\r\n\r\nmissing"),
    }
}

fn main() {
    let raw = "GET /hello HTTP/1.1\r\nHost: localhost\r\n\r\n";
    match parse(raw) {
        Some(request) => {
            println!("{} {}", request.method, request.path);
            let reply = response(&request.path);
            println!("{}", reply.lines().next().unwrap_or(""));
        }
        None => println!("bad request"),
    }

    println!("bad: {:?}", parse("nonsense").is_none());
    let missing = response("/nope");
    println!("404: {}", missing.lines().next().unwrap_or(""));
}
