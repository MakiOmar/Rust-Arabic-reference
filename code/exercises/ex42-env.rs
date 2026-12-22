use std::env;

// In edition 2024, set_var and remove_var are unsafe: they can race with
// other threads reading the environment. This sample stays on edition 2021.
fn main() {
    env::set_var("RUST_AR_DEMO", "on");
    println!("value: {:?}", env::var("RUST_AR_DEMO"));

    env::remove_var("RUST_AR_DEMO");
    println!("after remove: {:?}", env::var("RUST_AR_DEMO").is_err());
    println!("missing os: {}", env::var_os("RUST_AR_DEMO").is_none());

    let args = env::args().count();
    println!("args at least one: {}", args >= 1);

    let temp = env::temp_dir();
    println!("temp is absolute: {}", temp.is_absolute());
}
