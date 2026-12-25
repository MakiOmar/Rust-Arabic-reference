fn first_word(text: &str) -> Option<&str> {
    text.split_whitespace().next()
}

fn length_of_first(text: &str) -> Option<usize> {
    first_word(text).map(str::len)
}

fn main() {
    let sentence = "alpha beta";
    println!("{:?}", first_word(sentence));
    println!("{:?}", length_of_first(sentence));

    let empty = "   ";
    println!("{:?}", length_of_first(empty));
    println!("{}", length_of_first(empty).unwrap_or(0));

    let nested: Option<Option<i32>> = Some(Some(5));
    println!("flattened: {:?}", nested.flatten());

    let mut taken = Some(String::from("value"));
    let inside = taken.take();
    println!("inside: {inside:?}");
    println!("after: {taken:?}");

    let result =
        length_of_first(empty).ok_or_else(|| String::from("no word"));
    println!("result: {result:?}");
}
