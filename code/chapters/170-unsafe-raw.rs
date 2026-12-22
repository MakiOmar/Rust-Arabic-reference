fn main() {
    let value = 41;
    let pointer: *const i32 = &value;

    // SAFETY: the pointer came from a live local, and it is read before the
    // value goes out of scope.
    let read = unsafe { *pointer };
    println!("read: {read}");

    let mut number = 1;
    let change: *mut i32 = &mut number;
    // SAFETY: the pointer is the only way this value is touched here.
    unsafe {
        *change += 1;
    }
    println!("number: {number}");
}
