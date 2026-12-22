use std::process::Command;

fn main() {
    let output = Command::new("echo")
        .arg("hello from a child process")
        .output()
        .expect("failed to run echo");

    println!("status: {}", output.status.success());
    println!(
        "stdout: {}",
        String::from_utf8_lossy(&output.stdout).trim()
    );
    println!("empty stderr: {}", output.stderr.is_empty());

    let failing =
        Command::new("false").status().expect("failed to run false");
    println!("false status: {}", failing.success());
}
