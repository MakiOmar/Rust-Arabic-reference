use std::mem::size_of;

fn main() {
    println!("String   = {} bytes", size_of::<String>());
    println!("&str     = {} bytes", size_of::<&str>());
    println!("&String  = {} bytes", size_of::<&String>());
    println!("i32      = {} bytes", size_of::<i32>());
}
