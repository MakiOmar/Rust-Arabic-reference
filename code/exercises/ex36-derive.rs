#[derive(Debug, Clone, PartialEq, Default)]
struct Settings {
    name: String,
    retries: u32,
    verbose: bool,
}

#[derive(Debug)]
#[allow(dead_code)]
struct Marker {
    note: &'static str,
}

fn main() {
    let base = Settings::default();
    println!("{base:?}");

    let custom = Settings {
        name: String::from("main"),
        retries: 3,
        ..Settings::default()
    };
    println!("{custom:?}");

    let copy = custom.clone();
    println!("equal: {}", copy == custom);
    println!("verbose: {}", custom.verbose);

    let marker = Marker { note: "kept" };
    println!("{marker:?}");
}
