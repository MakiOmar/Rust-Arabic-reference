// The `Vec` stays: the error is about taking an element out of it, not about
// the container. Only the borrow is added, so the fix changes nothing else.
// clippy would prefer an array here, and the array would hide that point.
#[allow(clippy::useless_vec)]
fn main() {
    let words = vec![String::from("a"), String::from("b")];
    let first = &words[0];

    println!("{first}");
}
