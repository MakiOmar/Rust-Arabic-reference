fn add_tag(tags: &mut String, tag: &str) {
    if tags.contains(tag) {
        println!("already there: {tag}");
        return;
    }
    if !tags.is_empty() {
        tags.push_str(", ");
    }
    tags.push_str(tag);
}

fn main() {
    let mut tags = String::from("rust");

    add_tag(&mut tags, "ownership");
    add_tag(&mut tags, "ownership");

    println!("{tags}");
}
