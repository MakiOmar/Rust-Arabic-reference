fn largest<T: PartialOrd>(list: &[T]) -> &T {
    let mut largest = &list[0];
    for item in list {
        if item > largest {
            largest = item;
        }
    }
    largest
}

fn main() {
    let numbers = vec![34, 50, 25, 100, 65];
    println!("أكبر عدد: {}", largest(&numbers));

    let words = vec![String::from("برتقال"), String::from("تفاح")];
    println!("أكبر كلمة ترتيبًا: {}", largest(&words));
}
