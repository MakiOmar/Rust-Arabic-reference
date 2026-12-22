use std::num::ParseIntError;

#[derive(Debug)]
enum ConfigError {
    Missing,
    BadNumber(ParseIntError),
}

fn read_port(text: &str) -> Result<u16, ConfigError> {
    let value =
        text.strip_prefix("port=").ok_or(ConfigError::Missing)?;
    let port = value.parse::<u16>().map_err(ConfigError::BadNumber)?;
    Ok(port)
}

fn main() {
    println!("{:?}", read_port("port=8080"));
    println!("{:?}", read_port("host=local"));
    println!("{:?}", read_port("port=abc").is_err());

    match read_port("port=99999") {
        Ok(port) => println!("ok: {port}"),
        Err(ConfigError::Missing) => println!("missing prefix"),
        Err(ConfigError::BadNumber(error)) => {
            println!("bad number: {error}")
        }
    }
}
