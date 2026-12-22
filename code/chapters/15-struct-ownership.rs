struct Article {
    title: String,
    words: usize,
}

impl Article {
    fn new(title: &str, words: usize) -> Self {
        Self {
            title: title.to_string(),
            words,
        }
    }

    fn title(&self) -> &str {
        &self.title
    }

    fn rename(&mut self, title: &str) {
        self.title = title.to_string();
    }

    fn is_short(&self) -> bool {
        self.words < 500
    }
}

fn main() {
    let mut article = Article::new("ownership", 320);
    println!("{} ({} words)", article.title(), article.words);

    if article.is_short() {
        article.rename("ownership, revisited");
    }

    println!("{}", article.title());
}
