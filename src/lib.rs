use numpy::{ndarray::Array2, IntoPyArray, PyArray2, PyReadonlyArray2, PyUntypedArrayMethods};
use pyo3::{exceptions::PyValueError, prelude::*};
use rayon::prelude::*;
use rustfft::{num_complex::Complex, FftPlanner};
mod earth;
mod wave;

fn require(ok: bool, msg: &str) -> PyResult<()> {
    if ok {
        Ok(())
    } else {
        Err(PyValueError::new_err(msg.to_owned()))
    }
}

#[pyfunction]
fn traces<'a>(
    py: Python<'a>,
    x: PyReadonlyArray2<'a, f64>,
    mode: &str,
    dt: f64,
    a: f64,
    b: f64,
) -> PyResult<Bound<'a, PyArray2<f64>>> {
    let (m, n) = (x.shape()[0], x.shape()[1]);
    require(n > 1 && m > 0 && dt > 0., "invalid trace shape or sampling")?;
    require(
        match mode {
            "bandpass" => a >= 0. && b > a && b <= 0.5 / dt,
            "agc" => a >= 1. && a <= n as f64,
            "envelope" | "phase" | "rms" | "integrate" => true,
            _ => false,
        },
        "invalid operation, window or frequency limits",
    )?;
    let mut y = x.as_slice()?.to_vec();
    let mut planner = FftPlanner::new();
    let f = planner.plan_fft_forward(n);
    let inv = planner.plan_fft_inverse(n);
    py.allow_threads(|| {
        y.par_chunks_mut(n).for_each(|row| {
            if mode == "integrate" {
                let mut s = b;
                for v in row {
                    s += a * *v;
                    *v = s;
                }
                return;
            }
            if mode == "agc" || mode == "rms" {
                let mut sums = vec![0.; n + 1];
                for i in 0..n {
                    sums[i + 1] = sums[i] + row[i] * row[i]
                }
                let w = a as usize;
                for i in 0..n {
                    let l = i.saturating_sub(w);
                    let r = (i + w + 1).min(n);
                    let rms = ((sums[r] - sums[l]) / (r - l) as f64).sqrt();
                    row[i] = if mode == "agc" {
                        row[i] / rms.max(1e-30)
                    } else {
                        rms
                    }
                }
                return;
            }
            let mut z: Vec<_> = row.iter().map(|&v| Complex::new(v, 0.)).collect();
            f.process(&mut z);
            for (i, v) in z.iter_mut().enumerate() {
                let hz = i.min(n - i) as f64 / (n as f64 * dt);
                *v *= if mode == "bandpass" {
                    if hz >= a && hz <= b {
                        1.
                    } else {
                        0.
                    }
                } else if i == 0 || 2 * i == n {
                    1.
                } else if 2 * i < n {
                    2.
                } else {
                    0.
                };
            }
            inv.process(&mut z);
            for (v, c) in row.iter_mut().zip(z) {
                *v = match mode {
                    "phase" => c.arg(),
                    "envelope" => c.norm() / n as f64,
                    _ => c.re / n as f64,
                }
            }
        })
    });
    Ok(Array2::from_shape_vec((m, n), y).unwrap().into_pyarray(py))
}

#[pyfunction]
fn gather(
    x: PyReadonlyArray2<f64>,
    offset: Vec<f64>,
    dt: f64,
    vel: Vec<f64>,
    mode: &str,
) -> PyResult<Vec<f64>> {
    let (m, n) = (x.shape()[0], x.shape()[1]);
    let data = x.as_slice()?;
    require(
        n > 1
            && m > 0
            && offset.len() == m
            && dt > 0.
            && !vel.is_empty()
            && vel.iter().all(|v| *v > 0.)
            && (mode == "scan" || vel.len() == 1 || vel.len() == n),
        "check offsets, dt and velocities",
    )?;
    let mut out = vec![
        0.;
        match mode {
            "scan" => vel.len() * n,
            "nmo" => m * n,
            _ => n,
        }
    ];
    for k in 0..if mode == "scan" { vel.len() } else { 1 } {
        let mut num = vec![0.; n];
        let mut den = vec![0.; n];
        for i in 0..n {
            let v = if mode == "scan" {
                vel[k]
            } else {
                vel[i % vel.len()]
            };
            let mut s = 0.;
            let mut q = 0.;
            let mut live = 0;
            for j in 0..m {
                let t = (i as f64).hypot(offset[j] / (v * dt));
                if t > (n - 1) as f64 {
                    continue;
                }
                let p = t as usize;
                let u = t - p as f64;
                let r = &data[j * n..(j + 1) * n];
                let val = r[p] * (1. - u) + r[(p + 1).min(n - 1)] * u;
                if mode == "nmo" {
                    out[j * n + i] = val
                }
                s += val;
                q += val * val;
                live += 1;
            }
            if mode == "stack" {
                out[i] = s / live.max(1) as f64
            }
            if live >= 2 {
                num[i] = s * s;
                den[i] = live as f64 * q
            }
        }
        if mode == "scan" {
            for i in 0..n {
                let w = i.saturating_sub(3)..(i + 4).min(n);
                out[k * n + i] =
                    num[w.clone()].iter().sum::<f64>() / den[w].iter().sum::<f64>().max(1e-30)
            }
        }
    }
    Ok(out)
}

#[pymodule]
fn _native(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(migrate, m)?)?;
    m.add_function(wrap_pyfunction!(deconvolve, m)?)?;
    m.add_function(wrap_pyfunction!(traces, m)?)?;
    m.add_function(wrap_pyfunction!(gather, m)?)?;
    m.add_function(wrap_pyfunction!(wave::solve, m)?)?;
    m.add_function(wrap_pyfunction!(earth::calculate, m)?)?;
    m.add_function(wrap_pyfunction!(earth::ricker, m)?)?;
    Ok(())
}

// Constant-velocity zero-offset diffraction summation on a regular line.
#[pyfunction]
fn migrate(
    x: PyReadonlyArray2<f64>,
    dt: f64,
    dx: f64,
    v: f64,
    aperture: usize,
) -> PyResult<Vec<f64>> {
    let (m, n) = (x.shape()[0], x.shape()[1]);
    let data = x.as_slice()?;
    require(
        m > 0 && n > 1 && dx > 0. && dt > 0. && v > 0. && aperture <= m,
        "invalid migration parameters",
    )?;
    let mut out = vec![0.; m * n];
    for j in 0..m {
        for i in 0..n {
            for k in j.saturating_sub(aperture)..(j + aperture + 1).min(m) {
                let t = (i as f64).hypot(2. * dx * j.abs_diff(k) as f64 / (v * dt));
                if t <= (n - 1) as f64 {
                    let p = t as usize;
                    let u = t - p as f64;
                    out[j * n + i] +=
                        data[k * n + p] * (1. - u) + data[k * n + (p + 1).min(n - 1)] * u;
                }
            }
        }
    }
    Ok(out)
}

#[pyfunction]
fn deconvolve(data: PyReadonlyArray2<f64>, wavelet: Vec<f64>, water: f64) -> PyResult<Vec<f64>> {
    let n = data.shape()[1];
    require(
        n > 0 && !wavelet.is_empty() && wavelet.len() <= n && water > 0.,
        "check length and water level",
    )?;
    let mut p = FftPlanner::new();
    let f = p.plan_fft_forward(n);
    let inv = p.plan_fft_inverse(n);
    let mut w: Vec<_> = wavelet.into_iter().map(|x| Complex::new(x, 0.)).collect();
    w.resize(n, Complex::default());
    f.process(&mut w);
    let peak = w.iter().map(|c| c.norm_sqr()).fold(0., f64::max);
    require(peak > 0., "empty spectrum")?;
    let mut out = Vec::new();
    for row in data.as_slice()?.chunks(n) {
        let mut z: Vec<_> = row.iter().map(|&x| Complex::new(x, 0.)).collect();
        f.process(&mut z);
        for (a, b) in z.iter_mut().zip(&w) {
            *a = *a * b.conj() / (b.norm_sqr() + water * peak)
        }
        inv.process(&mut z);
        out.extend(z.iter().map(|x| x.re / n as f64))
    }
    Ok(out)
}
