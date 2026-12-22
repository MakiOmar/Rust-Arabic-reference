use std::collections::VecDeque;

fn main() {
    let mut queue = VecDeque::from([1, 2, 3, 4]);
    let mut total = 0;

    while let Some(item) = queue.pop_front() {
        total += item;
    }

    println!("total: {total}");
    println!("left: {}", queue.len());
}
