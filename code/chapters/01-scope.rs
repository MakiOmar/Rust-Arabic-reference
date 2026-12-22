fn main() {
    {
        let s = String::from("hello");
        println!("inside the block: {s}");
    }

    // `s` is out of scope here; its heap memory was freed.
    println!("after the block");
}
