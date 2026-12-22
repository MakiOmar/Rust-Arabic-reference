use std::collections::HashMap;

fn main() {
    let mut counts: HashMap<&str, i32> = HashMap::new();
    for word in "a b a c a".split_whitespace() {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut pairs: Vec<(&str, i32)> = counts.into_iter().collect();
    pairs.sort_unstable();
    println!("{pairs:?}");

    let text = String::from("  alpha beta  ");
    println!("trimmed: {:?}", text.trim());
    println!(
        "parts: {:?}",
        text.split_whitespace().collect::<Vec<_>>()
    );
    println!("upper: {}", text.trim().to_uppercase());
    println!("contains: {}", text.contains("beta"));
    println!("replaced: {}", text.trim().replace("beta", "gamma"));
}
