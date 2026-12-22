struct Excerpt<'a> {
    part: &'a str,
}

fn main() {
    let novel = String::from("في البدء كان النص. ثم جاء الكود.");
    let first = novel.split('.').next().expect("جملة أولى");
    let excerpt = Excerpt { part: first };

    println!("{}", excerpt.part);
}
