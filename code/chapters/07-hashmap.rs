use std::collections::HashMap;

fn main() {
    let mut scores: HashMap<String, u32> = HashMap::new();
    scores.insert(String::from("Omar"), 90);
    scores.insert(String::from("Sara"), 85);

    match scores.get("Omar") {
        Some(score) => println!("Omar = {score}"),
        None => println!("no score"),
    }

    scores.entry(String::from("Omar")).or_insert(0);
    let count = scores.entry(String::from("Lina")).or_insert(70);
    *count += 5;

    let mut pairs: Vec<(&String, &u32)> = Vec::new();
    for pair in &scores {
        pairs.push(pair);
    }
    pairs.sort();
    for (name, score) in pairs {
        println!("{name}: {score}");
    }
}
