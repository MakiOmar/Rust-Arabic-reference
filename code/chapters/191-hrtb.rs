fn apply<F>(text: &str, f: F) -> String
where
    F: for<'a> Fn(&'a str) -> &'a str,
{
    f(text).to_string()
}

fn first(text: &str) -> &str {
    text.split_whitespace().next().unwrap_or("")
}

fn main() {
    println!("{}", apply("alpha beta", first));
    println!("{}", apply("alpha beta", |text| &text[..1]));

    let shorter: for<'a> fn(&'a str) -> &'a str = first;
    println!("{}", apply("gamma delta", shorter));
}
