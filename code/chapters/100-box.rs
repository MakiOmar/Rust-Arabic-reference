#[derive(Debug)]
enum List {
    Item(i32, Box<List>),
    End,
}

fn total(list: &List) -> i32 {
    match list {
        List::Item(value, rest) => value + total(rest),
        List::End => 0,
    }
}

fn main() {
    let list =
        List::Item(1, Box::new(List::Item(2, Box::new(List::End))));
    println!("{list:?}");
    println!("total: {}", total(&list));

    let boxed = Box::new(41 + 1);
    println!("{}", boxed);
    println!("{}", *boxed + 1);
}
