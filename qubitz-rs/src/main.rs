use qubitz::{gates, Qubit, Rng};
use std::process::ExitCode;

const VERSION_FLAGS: [&str; 4] = ["-v", "-V", "--version", "--Version"];

fn usage() {
    println!(
        "qubitz-rs {}\nusage: qubitz-rs state   [--theta DEG] [--phi DEG] [--gates G ...]\n       \
         qubitz-rs measure [--theta DEG] [--phi DEG] [--gates G ...] [--shots N] [--seed N]\n       \
         qubitz-rs gates\n       qubitz-rs -v",
        env!("CARGO_PKG_VERSION")
    );
}

fn opt(args: &[String], names: &[&str]) -> Option<String> {
    let i = args.iter().position(|a| names.contains(&a.as_str()))?;
    args.get(i + 1).cloned()
}

fn num(args: &[String], names: &[&str], default: f64) -> Result<f64, String> {
    match opt(args, names) {
        Some(v) => v.parse().map_err(|_| format!("not a number: {v}")),
        None => Ok(default),
    }
}

fn run(args: &[String]) -> Result<(), String> {
    let cmd = args.first().map(String::as_str).unwrap_or("");
    match cmd {
        "gates" => {
            println!("{}", gates().iter().map(|g| g.name).collect::<Vec<_>>().join(" "));
            return Ok(());
        }
        "state" | "measure" => {}
        _ => {
            usage();
            return Ok(());
        }
    }
    let theta = num(args, &["--theta"], 0.0)?.to_radians();
    let phi = num(args, &["--phi"], 0.0)?.to_radians();
    let mut q = Qubit::from_angles(theta, phi);
    if let Some(i) = args.iter().position(|a| a == "--gates" || a == "-g") {
        for g in args[i + 1..].iter().take_while(|a| !a.starts_with('-')) {
            q.apply(g)?;
        }
    }
    let (p0, p1) = q.probabilities();
    let [x, y, z] = q.bloch();
    let (th, ph) = q.angles();
    println!("Probabilities:  P(0) = {:.2}%   P(1) = {:.2}%", p0 * 100.0, p1 * 100.0);
    println!("Bloch vector: x = {x:+.3}  y = {y:+.3}  z = {z:+.3}");
    println!("Angles:       θ = {:.1}°   φ = {:.1}°", th.to_degrees(), ph.to_degrees());
    if cmd == "measure" {
        let shots = num(args, &["--shots", "-n"], 1000.0)?.max(1.0) as u64;
        let mut rng = match opt(args, &["--seed"]) {
            Some(s) => Rng::seeded(s.parse().map_err(|_| format!("not a number: {s}"))?),
            None => Rng::from_time(),
        };
        let (zeros, ones) = q.sample(shots, &mut rng);
        println!("\n{shots} measurements: 0 → {zeros}, 1 → {ones}");
    }
    Ok(())
}

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.iter().any(|a| VERSION_FLAGS.contains(&a.as_str())) {
        println!("qubitz-rs {}", env!("CARGO_PKG_VERSION"));
        return ExitCode::SUCCESS;
    }
    match run(&args) {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("error: {e}");
            ExitCode::from(2)
        }
    }
}
