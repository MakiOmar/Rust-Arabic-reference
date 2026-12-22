enum Maybe<T> {
    Nothing,
    Just(T),
}

fn main() {
    let one: Maybe<i32> = Maybe::Just(7);
    if let Maybe::Just(number) = one {
        println!("القيمة {number}");
    }

    let nothing: Maybe<i32> = Maybe::Nothing;
    if let Maybe::Just(number) = nothing {
        println!("القيمة {number}");
    } else {
        println!("لا شيء");
    }
}
