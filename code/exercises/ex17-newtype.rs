use std::fmt;

struct Log(Vec<String>);

impl fmt::Display for Log {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        for line in &self.0 {
            writeln!(f, "- {line}")?;
        }
        Ok(())
    }
}

fn main() {
    let log = Log(vec![
        String::from("start"),
        String::from("load"),
        String::from("done"),
    ]);
    println!("{log}");
}
