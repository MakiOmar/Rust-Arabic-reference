trait Summary {
    fn headline(&self) -> String;

    fn summarize(&self) -> String {
        format!("اقرأ: {}", self.headline())
    }
}

struct Article {
    title: String,
}

struct Note {
    body: String,
}

impl Summary for Article {
    fn headline(&self) -> String {
        self.title.clone()
    }
}

impl Summary for Note {
    fn headline(&self) -> String {
        String::from("ملاحظة")
    }

    fn summarize(&self) -> String {
        format!("{}: {}", self.headline(), self.body)
    }
}

fn main() {
    let article = Article {
        title: String::from("الـ traits"),
    };
    let note = Note {
        body: String::from("لا تنسَ التمرين"),
    };

    println!("{}", article.summarize());
    println!("{}", note.summarize());
}
