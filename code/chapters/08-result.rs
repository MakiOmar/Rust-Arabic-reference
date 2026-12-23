use std::io::{self, Read};

fn read_name() -> Result<String, io::Error> {
    let mut buffer = String::new();
    io::stdin().read_to_string(&mut buffer)?;
    Ok(buffer.trim().to_string())
}

fn main() {
    let result = read_name();

    match &result {
        Ok(name) => println!("name = {name}"),
        Err(error) => println!("could not read: {error}"),
    }

    let name = match result {
        Ok(name) => name,
        Err(_) => String::from("unknown"),
    };
    println!("final name = {name}");
}
