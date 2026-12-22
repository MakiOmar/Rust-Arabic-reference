fn main() {
    let kept;
    {
        let short = String::from("سطر");
        kept = &short;
    }
    println!("{}", kept);
}
