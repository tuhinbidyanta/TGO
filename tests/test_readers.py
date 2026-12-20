import numpy as np
import pytest
import tgeo.io as io
import tgeo.datadtructure as ds
import tgo.datastructure
import matplotlib.pyplot as plt


def test_tree(tmp_path):
    assert ds is tgo.datastructure
    x = np.arange(24, dtype=">f4").reshape(2, 3, 4)
    path = tmp_path / "shots.dat"
    x.tofile(path)
    d = io.read(path, dtype=">f4", shape=x.shape, axes=["shot", "time", "receiver"])
    np.testing.assert_equal(d.data, x)
    assert "receiver=4" in d._repr_html_()
    d.diagram().savefig(tmp_path / "tree.svg")
    plt.close("all")
    with pytest.raises(ValueError):
        io.read(path, dtype="f8", shape=x.shape)
    with pytest.raises(ValueError):
        io.read("missing.unknown")
    np.save(tmp_path / "x.npy", x)
    assert isinstance(io.read(tmp_path / "x.npy").data, np.memmap)
    np.savez(tmp_path / "x.npz", cube=x)
    np.testing.assert_equal(io.read(tmp_path / "x.npz")["cube"], x)
    for suffix in ["json", "geojson"]:
        p = tmp_path / ("x." + suffix)
        p.write_text('{"type":"FeatureCollection","features":[]}')
        assert "FeatureCollection" in ds.html(io.read(p))
    assert "&lt;script&gt;" in ds.html({"<script>": 1})
    assert "Increase" in ds.html(list(range(100)), limit=2)
    assert "DAS" in ds.html(ds.catalog())
    assert "GR" in ds.html([np.zeros(3, dtype=[("GR", "f4")])])


def test_tables(tmp_path):
    pd = pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")
    df = pd.DataFrame({"X": [1, 3], "Y": [4, 6]})
    for ext in ["csv", "tsv", "txt", "xyz", "parquet", "xlsx"]:
        p = tmp_path / ("x." + ext)
        if ext == "xlsx":
            df.to_excel(p, index=False)
        elif ext == "parquet":
            df.to_parquet(p)
        else:
            df.to_csv(
                p,
                index=False,
                header=ext in ["csv", "tsv"],
                sep={"csv": ",", "tsv": "\t"}.get(ext, " "),
            )
        d = io.read(p)
        np.testing.assert_equal(d.data.to_numpy(), df.to_numpy())
        assert "int64" in ds.html(d)


def test_scientific(tmp_path):
    h5 = pytest.importorskip("h5py")
    nc = pytest.importorskip("netCDF4")
    z = pytest.importorskip("zarr")
    from scipy.io import savemat

    x = np.arange(8).reshape(2, 4)
    with h5.File(tmp_path / "x.h5", "w") as f:
        f["group/data"] = x
    np.testing.assert_equal(io.read(tmp_path / "x.h5")["group"]["data"], x)
    np.testing.assert_equal(io.read(tmp_path / "x.h5", key="group/data").data, x)
    savemat(tmp_path / "x.mat", {"x": x})
    np.testing.assert_equal(io.read(tmp_path / "x.mat")["x"], x)
    with nc.Dataset(tmp_path / "x.nc", "w") as f:
        f.createDimension("z", 2)
        f.createDimension("x", 4)
        v = f.createVariable("v", "f4", ("z", "x"))
        v.units = "m/s"
        v[:] = x
    np.testing.assert_equal(io.read(tmp_path / "x.nc")["variables"]["v"], x)
    z.save(str(tmp_path / "x.zarr"), x)
    np.testing.assert_equal(io.read(tmp_path / "x.zarr").data[:], x)


def test_waveforms(tmp_path):
    ob = pytest.importorskip("obspy")
    x = np.arange(32, dtype="f4")
    for fmt in ["MSEED", "SU", "SAC"]:
        path = tmp_path / ("a." + fmt.lower())
        ob.Stream([ob.Trace(x, header={"delta": 0.002})]).write(str(path), format=fmt)
        np.testing.assert_equal(io.read(path)[0]["samples"], x)


def test_raster(tmp_path):
    rio = pytest.importorskip("rasterio")
    p = tmp_path / "grid.tif"
    with rio.open(
        p,
        "w",
        driver="GTiff",
        width=3,
        height=2,
        count=1,
        dtype="float32",
        crs="EPSG:4326",
        transform=rio.transform.from_origin(80, 24, 0.1, 0.1),
    ) as f:
        f.write(np.ones((2, 3), dtype="f4"), 1)
    d = io.read(p)
    assert "band=1" in ds.html(d) and d["crs"] == "EPSG:4326"


def test_segy_metadata(tmp_path):
    import segyio

    p = tmp_path / "x.sgy"
    segyio.tools.from_array2D(str(p), np.ones((4, 20), dtype="f4"), dt=2000)
    dataset = io.read(p, headers={"inline": 189, "crossline": 193})
    assert dataset["headers"]["inline"].shape == (4,)
    assert "time=20" in ds.html(dataset)
    assert "Axis 1" in ds.html(dataset)
