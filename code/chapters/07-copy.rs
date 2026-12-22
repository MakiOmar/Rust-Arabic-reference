fn main() {
    let x = 5;
    let y = x; // i32 is Copy, so x stays usable

    println!("x = {x}, y = {y}");

    let t = (1, 2.5, true); // a tuple of Copy types is Copy as well
    let u = t;
    println!("{t:?} and {u:?}");
}
