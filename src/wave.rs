// Constant-density acoustic recurrence. Coordinates are interior (z,x) nodes.
use super::*;
#[pyfunction]
#[pyo3(signature = (v, dx, dt, src, rec, w, pad, obs=None))]
#[allow(clippy::too_many_arguments)]
pub fn solve(
    py: Python<'_>,
    v: PyReadonlyArray2<f64>,
    dx: f64,
    dt: f64,
    src: Vec<(usize, usize)>,
    rec: Vec<(usize, usize)>,
    w: Vec<f64>,
    pad: usize,
    obs: Option<Vec<f64>>,
) -> PyResult<(Vec<f64>, f64, Vec<f64>)> {
    let (h, n) = (v.shape()[0], v.shape()[1]);
    let size = h * n;
    let v = v.as_slice()?.to_vec();
    require(
        h >= 3
            && n >= 3
            && pad < h.min(n) / 2
            && dx > 0.
            && dt > 0.
            && v.iter().all(|&x| x > 0. && x * dt / dx < 0.707),
        "invalid grid, padding, velocity or unstable CFL (vmax dt/dx must be below 0.707)",
    )?;
    require(
        !src.is_empty()
            && !rec.is_empty()
            && !w.is_empty()
            && src
                .iter()
                .chain(&rec)
                .all(|&(z, x)| z > 0 && z < h - 1 && x > 0 && x < n - 1),
        "sources and receivers must be interior grid nodes",
    )?;
    let nt = w.len();
    let nr = rec.len();
    let count = nt * nr * src.len();
    require(
        obs.as_ref().map_or(true, |d| d.len() == count),
        "observed data length mismatch",
    )?;
    let a = (dt / dx).powi(2);
    Ok(py.allow_threads(move || {
        let mut pred = vec![0.; count];
        let mut grad = vec![0.; size];
        let mut loss = 0.;
        let mut nodes = Vec::new();
        let mut damp = vec![0.; size];
        for z in 1..h - 1 {
            for x in 1..n - 1 {
                let i = z * n + x;
                nodes.push(i);
                let edge = z.min(h - 1 - z).min(x.min(n - 1 - x));
                let r = pad.saturating_sub(edge) as f64 / pad.max(1) as f64;
                damp[i] = (-0.15 * r * r).exp();
            }
        }
        let lap = |u: &[f64], i: usize| u[i - 1] + u[i + 1] + u[i - n] + u[i + n] - 4. * u[i];
        for (s, (z, x)) in src.into_iter().enumerate() {
            let mut prev = vec![0.; size];
            let mut cur = prev.clone();
            let mut next = prev.clone();
            let mut hist = Vec::new();
            for t in 0..nt {
                if obs.is_some() {
                    hist.push(cur.clone())
                }
                for &i in &nodes {
                    next[i] = damp[i] * (2. * cur[i] - prev[i] + a * v[i] * v[i] * lap(&cur, i))
                }
                next[z * n + x] += w[t];
                for (j, &(rz, rx)) in rec.iter().enumerate() {
                    let k = (s * nt + t) * nr + j;
                    pred[k] = next[rz * n + rx];
                    if let Some(d) = &obs {
                        loss += 0.5 * (pred[k] - d[k]).powi(2)
                    }
                }
                std::mem::swap(&mut prev, &mut cur);
                std::mem::swap(&mut cur, &mut next);
            }
            if let Some(d) = &obs {
                // Reverse the exact discrete update, including the sponge on the output.
                let mut adj = vec![0.; size];
                let mut carry = adj.clone();
                for t in (0..nt).rev() {
                    for (j, &(rz, rx)) in rec.iter().enumerate() {
                        let k = (s * nt + t) * nr + j;
                        adj[rz * n + rx] += pred[k] - d[k]
                    }
                    for &i in &nodes {
                        let q = damp[i] * adj[i];
                        grad[i] += 2. * a * v[i] * lap(&hist[t], i) * q;
                        let b = a * v[i] * v[i] * q;
                        carry[i] += 2. * q - 4. * b;
                        for j in [i - 1, i + 1, i - n, i + n] {
                            carry[j] += b
                        }
                        adj[i] = -q;
                    }
                    std::mem::swap(&mut adj, &mut carry);
                }
            }
        }
        (pred, loss, grad)
    }))
}
