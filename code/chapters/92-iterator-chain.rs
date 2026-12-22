fn main() {
    let lines = [
        "الـ ownership قلب اللغة",
        "الـ iterators تختصر الحلقات",
        "الـ ownership يمنع النسخ الخاطئ",
    ];

    let matches: Vec<(usize, &str)> = lines
        .iter()
        .enumerate()
        .filter(|(_, line)| line.contains("ownership"))
        .map(|(index, line)| (index + 1, *line))
        .collect();

    for (number, line) in &matches {
        println!("{number}: {line}");
    }
    println!("{}", matches.len());
}
