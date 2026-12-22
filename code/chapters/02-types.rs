fn main() {
    let age: u8 = 40;
    let price: f64 = 19.99;
    let ready: bool = true;
    let letter: char = 'R';
    let greeting: &str = "hello";
    let owned: String = String::from("hello");

    println!("age = {age}");
    println!("price = {price}");
    println!("ready = {ready}");
    println!("letter = {letter}");
    println!("greeting = {greeting}");
    println!("owned = {owned}");
    println!("age as a float = {}", f64::from(age));
}
