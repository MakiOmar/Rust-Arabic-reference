fn no_dangle() -> String {
    String::from("hello")
}

fn main() {
    let r = no_dangle();
    println!("{r}");
}
