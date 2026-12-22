fn main() {
    let name = "Omar";
    println!("{name}");

    let mut count = 0;
    count += 1;
    println!("count = {count}");

    let count = count * 10;
    println!("count after shadowing = {count}");
}
