fn read_it(text: &String) {
    println!("read: {text}");
}

fn take_it(text: String) {
    println!("took: {text}");
}

fn main() {
    let text = String::from("ownership");

    read_it(&text);
    println!("after read_it: {text}");

    take_it(text);
    // println!("after take_it: {text}"); // E0382: text was moved into take_it
}
