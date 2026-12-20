use super::*;
#[pyfunction]
pub fn ricker(f: f64, dt: f64, n: usize, delay: f64) -> PyResult<Vec<f64>> {
    require(
        f > 0. && dt > 0. && f * dt < 0.5 && n > 0,
        "check frequency and sampling",
    )?;
    Ok((0..n)
        .map(|i| {
            let a = (std::f64::consts::PI * f * (i as f64 * dt - delay)).powi(2);
            (1. - 2. * a) * (-a).exp()
        })
        .collect())
}
#[pyfunction]
pub fn calculate(mode: &str, x: Vec<f64>, y: Vec<f64>, p: [f64; 4]) -> PyResult<Vec<f64>> {
    require(x.len() == y.len(), "array length mismatch")?;
    let [a, b, c, d] = p;
    let mut out = Vec::new();
    for (i, (&u, v)) in x.iter().zip(y).enumerate() {
        let val = match mode {
            "linear" => (u - a) / (b - a),
            "archie" if u > 0. && v > 0. => (a * b / (u * v.powf(c))).powf(1. / d),
            "archie" => f64::NAN,
            "timur" => a * u.powf(b) / v.powf(c),
            "product" => u * v,
            "rc" => {
                if i == 0 {
                    0.
                } else {
                    (u - x[i - 1]) / (u + x[i - 1])
                }
            }
            "impedance" => {
                if i == 0 {
                    a
                } else {
                    out[i - 1] * (1. + u) / (1. - u)
                }
            }
            "gravity" => 6.67430e-6 * a * b / ((u - c).powi(2) + b * b).powf(1.5),
            "magnetic" => {
                100. * a * (2. * b * b - (u - c).powi(2)) / ((u - c).powi(2) + b * b).powf(2.5)
            }
            "wenner" => 2. * std::f64::consts::PI * a * u / v,
            "skin" => (u / (std::f64::consts::PI * v * 1.2566370614e-6)).sqrt(),
            "step" => (u - a * v).clamp(b, c),
            "pick" => {
                if u.abs() >= a {
                    1.
                } else {
                    0.
                }
            }
            _ => return Err(PyValueError::new_err("unknown operation")),
        };
        out.push(if mode == "linear" || mode == "archie" {
            val.clamp(0., 1.)
        } else {
            val
        })
    }
    Ok(out)
}
