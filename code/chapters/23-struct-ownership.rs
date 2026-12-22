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

    fn into_title(self) -> String {
        self.title
    }
}

fn main() {
    let mut article = Article::new("ownership", 1200);
    println!("{} ({} words)", article.title(), article.words);

    article.rename("borrow");
    println!("{}", article.title());

    let owned = article.into_title();
    println!("{owned}");
}
