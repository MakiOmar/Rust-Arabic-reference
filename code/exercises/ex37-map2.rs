use std::collections::HashMap;

fn main() {
    let words = ["alpha", "beta", "alpha", "gamma"];

    let counts: HashMap<&str, usize> =
        words.iter().fold(HashMap::new(), |mut map, word| {
            *map.entry(*word).or_insert(0) += 1;
            map
        });

    let mut keys: Vec<&&str> = counts.keys().collect();
    keys.sort_unstable();
    for key in keys {
        println!("{key}: {}", counts[*key]);
    }

    println!("beta: {:?}", counts.get("beta"));
    println!("missing: {:?}", counts.get("delta"));
    println!("total keys: {}", counts.len());

    let lengths: HashMap<&str, usize> =
        words.iter().map(|w| (*w, w.len())).collect();
    println!("lengths: {}", lengths.len());
    println!("alpha length: {}", lengths["alpha"]);
}
