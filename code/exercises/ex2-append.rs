fn add_tag(tags: &mut Vec<String>, tag: &str) {
    tags.push(tag.to_string());
}

fn main() {
    let mut tags = vec![String::from("rust")];

    add_tag(&mut tags, "ownership");
    add_tag(&mut tags, "borrow");

    println!("{tags:?}");
}
