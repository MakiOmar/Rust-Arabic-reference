trait Summary {
    fn summarize(&self) -> String;
}

struct Article {
    title: String,
    author: String,
}

struct Tweet {
    user: String,
    body: String,
}

impl Summary for Article {
    fn summarize(&self) -> String {
        format!("{} ({})", self.title, self.author)
    }
}

impl Summary for Tweet {
    fn summarize(&self) -> String {
        format!("{}: {}", self.user, self.body)
    }
}

fn main() {
    let article = Article {
        title: String::from("كيف تعمل الملكية"),
        author: String::from("سارة"),
    };
    let tweet = Tweet {
        user: String::from("omar"),
        body: String::from("أول trait"),
    };

    println!("{}", article.summarize());
    println!("{}", tweet.summarize());
}
