struct Request {
    method: String,
    path: String,
}

fn parse(raw: &str) -> Result<Request, String> {
    let line =
        raw.lines().next().ok_or_else(|| String::from("empty"))?;
    let mut parts = line.split_whitespace();
    let method =
        parts.next().ok_or_else(|| String::from("no method"))?;
    let path = parts.next().ok_or_else(|| String::from("no path"))?;
    let version =
        parts.next().ok_or_else(|| String::from("no version"))?;
    if !version.starts_with("HTTP/") {
        return Err(format!("bad version: {version}"));
    }
    Ok(Request {
        method: method.to_string(),
        path: path.to_string(),
    })
}

fn main() {
    let ok = "GET /hello HTTP/1.1\r\n\r\n";
    match parse(ok) {
        Ok(request) => println!("{} {}", request.method, request.path),
        Err(error) => println!("error: {error}"),
    }

    for bad in ["", "GET", "GET /hello", "GET /hello SMTP/1.1"] {
        match parse(bad) {
            Ok(_) => println!("accepted: {bad:?}"),
            Err(error) => println!("rejected: {error}"),
        }
    }
}
