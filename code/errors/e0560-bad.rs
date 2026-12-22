struct User {
    name: String,
    age: u32,
}

fn main() {
    let user = User {
        name: String::from("Omar"),
        years: 40,
    };
    println!("{}", user.name);
}
