use std::env;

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
