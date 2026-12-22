fn split_two(slice: &mut [i32]) -> (&mut [i32], &mut [i32]) {
    let len = slice.len();
    let mid = len / 2;
    let ptr = slice.as_mut_ptr();

    // SAFETY: mid is inside the slice, and the two ranges do not overlap, so no
    // two mutable references ever point at the same element.
    unsafe {
        (
            std::slice::from_raw_parts_mut(ptr, mid),
            std::slice::from_raw_parts_mut(ptr.add(mid), len - mid),
        )
    }
}

fn main() {
    let mut values = [1, 2, 3, 4, 5];
    {
        let (left, right) = split_two(&mut values);
        left[0] = 10;
        right[0] = 40;
    }
    println!("{values:?}");
}
