//! Parameter expressions: `pi/2`, `-3*pi/4`, `2^0.5`, `acos(1/3)`, `theta + pi` …

use std::collections::HashMap;
use std::f64::consts::{E, PI, TAU};

pub fn eval(src: &str, vars: &HashMap<String, f64>) -> Result<f64, String> {
    let toks = lex(src)?;
    let mut p = P { t: toks, i: 0, vars };
    let v = p.sum()?;
    if p.i != p.t.len() {
        return Err(format!("unexpected '{}' in expression '{src}'", p.t[p.i]));
    }
    Ok(v)
}

fn lex(s: &str) -> Result<Vec<String>, String> {
    let mut out = Vec::new();
    let cs: Vec<char> = s.chars().collect();
    let mut i = 0;
    while i < cs.len() {
        let ch = cs[i];
        if ch.is_whitespace() {
            i += 1;
        } else if ch.is_ascii_digit() || ch == '.' {
            let st = i;
            while i < cs.len() && (cs[i].is_ascii_digit() || cs[i] == '.') {
                i += 1;
            }
            if i < cs.len() && (cs[i] == 'e' || cs[i] == 'E') {
                let save = i;
                i += 1;
                if i < cs.len() && (cs[i] == '+' || cs[i] == '-') {
                    i += 1;
                }
                if i < cs.len() && cs[i].is_ascii_digit() {
                    while i < cs.len() && cs[i].is_ascii_digit() {
                        i += 1;
                    }
                } else {
                    i = save;
                }
            }
            out.push(cs[st..i].iter().collect());
        } else if ch.is_alphabetic() || ch == '_' {
            let st = i;
            while i < cs.len() && (cs[i].is_alphanumeric() || cs[i] == '_') {
                i += 1;
            }
            out.push(cs[st..i].iter().collect());
        } else if "+-*/^()".contains(ch) {
            if ch == '*' && i + 1 < cs.len() && cs[i + 1] == '*' {
                out.push("^".into());
                i += 2;
            } else {
                out.push(ch.to_string());
                i += 1;
            }
        } else {
            return Err(format!("unexpected character '{ch}' in expression '{s}'"));
        }
    }
    Ok(out)
}

struct P<'a> {
    t: Vec<String>,
    i: usize,
    vars: &'a HashMap<String, f64>,
}

impl P<'_> {
    fn peek(&self) -> Option<&str> {
        self.t.get(self.i).map(String::as_str)
    }
    fn next(&mut self) -> Option<String> {
        let v = self.t.get(self.i).cloned();
        self.i += 1;
        v
    }
    fn sum(&mut self) -> Result<f64, String> {
        let mut v = self.prod()?;
        while let Some(op) = self.peek() {
            match op {
                "+" => {
                    self.i += 1;
                    v += self.prod()?
                }
                "-" => {
                    self.i += 1;
                    v -= self.prod()?
                }
                _ => break,
            }
        }
        Ok(v)
    }
    fn prod(&mut self) -> Result<f64, String> {
        let mut v = self.unary()?;
        while let Some(op) = self.peek() {
            match op {
                "*" => {
                    self.i += 1;
                    v *= self.unary()?
                }
                "/" => {
                    self.i += 1;
                    v /= self.unary()?
                }
                _ => break,
            }
        }
        Ok(v)
    }
    fn unary(&mut self) -> Result<f64, String> {
        match self.peek() {
            Some("-") => {
                self.i += 1;
                Ok(-self.unary()?)
            }
            Some("+") => {
                self.i += 1;
                self.unary()
            }
            _ => self.power(),
        }
    }
    fn power(&mut self) -> Result<f64, String> {
        let b = self.atom()?;
        if self.peek() == Some("^") {
            self.i += 1;
            let e = self.unary()?;
            return Ok(b.powf(e));
        }
        Ok(b)
    }
    fn atom(&mut self) -> Result<f64, String> {
        let t = self.next().ok_or("expression ends too early")?;
        if t == "(" {
            let v = self.sum()?;
            if self.next().as_deref() != Some(")") {
                return Err("missing ')'".into());
            }
            return Ok(v);
        }
        if let Ok(v) = t.parse::<f64>() {
            return Ok(v);
        }
        if self.peek() == Some("(") {
            self.i += 1;
            let a = self.sum()?;
            if self.next().as_deref() != Some(")") {
                return Err(format!("missing ')' after {t}("));
            }
            return Ok(match t.as_str() {
                "sin" => a.sin(),
                "cos" => a.cos(),
                "tan" => a.tan(),
                "asin" | "arcsin" => a.asin(),
                "acos" | "arccos" => a.acos(),
                "atan" | "arctan" => a.atan(),
                "exp" => a.exp(),
                "ln" | "log" => a.ln(),
                "sqrt" => a.sqrt(),
                "abs" => a.abs(),
                "deg" => a.to_radians(),
                _ => return Err(format!("unknown function '{t}'")),
            });
        }
        match t.as_str() {
            "pi" | "PI" | "π" => Ok(PI),
            "tau" | "τ" => Ok(TAU),
            "e" | "euler" => Ok(E),
            _ => self.vars.get(&t).copied().ok_or_else(|| format!("unknown name '{t}' in expression")),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn e(s: &str) -> f64 {
        eval(s, &HashMap::new()).unwrap()
    }

    #[test]
    fn arithmetic() {
        assert!((e("pi/2") - PI / 2.0).abs() < 1e-15);
        assert!((e("-3*pi/4") + 3.0 * PI / 4.0).abs() < 1e-15);
        assert!((e("2^0.5") - 2f64.sqrt()).abs() < 1e-15);
        assert!((e("2**3") - 8.0).abs() < 1e-15);
        assert!((e("1.5e-1 + acos(0)") - (0.15 + PI / 2.0)).abs() < 1e-15);
        assert!((e("-2^2") + 4.0).abs() < 1e-15);
        assert!((e("π") - PI).abs() < 1e-15);
    }

    #[test]
    fn variables_and_errors() {
        let mut v = HashMap::new();
        v.insert("theta".to_string(), 0.5);
        assert!((eval("theta*2", &v).unwrap() - 1.0).abs() < 1e-15);
        assert!(eval("phi", &v).is_err());
        assert!(eval("(1+2", &v).is_err());
    }
}
