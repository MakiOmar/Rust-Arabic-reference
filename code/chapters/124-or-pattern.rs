fn main() {
    for code in [200, 301, 404, 500] {
        let kind = match code {
            200 | 204 => "success",
            301 | 302 => "redirect",
            404 | 410 => "missing",
            _ => "other",
        };
        println!("{code}: {kind}");
    }
}
