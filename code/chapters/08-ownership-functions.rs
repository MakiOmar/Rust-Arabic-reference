fn main() {
    let s = String::from("hello");
    takes_ownership(s);
    // println!("{s}"); // E0382: s was moved into the function

    let n = 5;
    makes_copy(n);
    println!("n is still {n}");

    let s2 = gives_ownership();
    let s3 = takes_and_gives_back(s2);

    let (s4, len) = calculate_length(s3);
    println!("{s4} has {len} bytes");
}

fn takes_ownership(some_string: String) {
    println!("{some_string}");
}

fn makes_copy(some_integer: i32) {
    println!("{some_integer}");
}

fn gives_ownership() -> String {
    String::from("from the function")
}

fn takes_and_gives_back(a_string: String) -> String {
    a_string
}

fn calculate_length(s: String) -> (String, usize) {
    let len = s.len();
    (s, len)
}
