use std::fmt;

trait Named: fmt::Display {
    fn label(&self) -> String {
        format!("name: {self}")
    }
}

struct User {
    name: String,
}

impl fmt::Display for User {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}", self.name)
    }
}

impl Named for User {}

fn main() {
    let user = User {
        name: String::from("Omar"),
    };
    println!("{}", user.label());
}
