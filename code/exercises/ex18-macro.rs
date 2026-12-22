use std::collections::HashMap;

macro_rules! map_of {
    ($($key:expr => $value:expr),* $(,)?) => {{
        let mut map = HashMap::new();
        $( map.insert($key, $value); )*
        map
    }};
}

fn main() {
    let ages = map_of!("Omar" => 40, "Sara" => 32,);
    println!("Omar: {}", ages["Omar"]);
    println!("entries: {}", ages.len());
}
