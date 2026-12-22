fn first<T>(list: &[T]) -> Option<&T> {
    if list.is_empty() {
        None
    } else {
        Some(&list[0])
    }
}

fn main() {
    let numbers = [10, 20, 30];
    let words = ["قلم", "ورقة"];
    let empty: [i32; 0] = [];

    println!("{:?}", first(&numbers));
    println!("{:?}", first(&words));
    println!("{:?}", first(&empty));
}
