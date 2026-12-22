struct User {
    name: String,
    age: u32,
}

fn main() {
    let user = User {
        name: String::from("Omar"),
        age: 40,
    };
    println!("{} is {}", user.name, user.age);
}
