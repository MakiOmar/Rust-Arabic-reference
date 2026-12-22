struct User {
    name: String,
    age: u32,
    active: bool,
}

fn main() {
    let mut user = User {
        name: String::from("Omar"),
        age: 40,
        active: true,
    };

    println!("{} is {} (active: {})", user.name, user.age, user.active);

    user.age = 41;
    println!("{} is now {}", user.name, user.age);

    let built = build_user(String::from("Sara"), 33);
    println!("{} is {}", built.name, built.age);
}

fn build_user(name: String, age: u32) -> User {
    User {
        name,
        age,
        active: true,
    }
}
