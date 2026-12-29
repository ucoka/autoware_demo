"""Split a point cloud map into tiles: split_map.py <map directory> <output directory>

Autoware loads only the tiles near the vehicle. With one big file, a single node needs over 7 GB.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

TILE = 20  # [m]
TYPES = {("F", 4): "f4", ("F", 8): "f8", ("U", 1): "u1", ("U", 2): "u2", ("U", 4): "u4",
         ("I", 1): "i1", ("I", 2): "i2", ("I", 4): "i4"}

source, out = Path(sys.argv[1]), Path(sys.argv[2])
with open(source / "pointcloud_map.pcd", "rb") as f:
    header = {}
    while "DATA" not in header:
        words = f.readline().decode().split()
        header[words[0]] = words[1:]
    if header["DATA"] != ["binary"]:
        sys.exit(f"Unsupported format: {header['DATA']}")
    names = [n if n != "_" else f"_{i}" for i, n in enumerate(header["FIELDS"])]
    dtype = np.dtype([(n, TYPES[t, int(s)], (int(c),)) if int(c) > 1 else (n, TYPES[t, int(s)])
                      for n, t, s, c in zip(names, header["TYPE"], header["SIZE"], header["COUNT"])])
    points = np.fromfile(f, dtype, int(header["POINTS"][0]))

cloud = np.zeros(len(points), [("x", "f4"), ("y", "f4"), ("z", "f4"), ("intensity", "f4")])
for name in cloud.dtype.names:
    if name in points.dtype.names:
        cloud[name] = points[name]
cloud = cloud[np.isfinite(cloud["x"]) & np.isfinite(cloud["y"]) & np.isfinite(cloud["z"])]

ix = np.floor(cloud["x"] / TILE).astype(int)
iy = np.floor(cloud["y"] / TILE).astype(int)
order = np.lexsort((iy, ix))
cloud, ix, iy = cloud[order], ix[order], iy[order]
starts = np.flatnonzero(np.r_[True, (np.diff(ix) != 0) | (np.diff(iy) != 0)])

tiles = out / "pointcloud_map.pcd"  # a directory: Autoware accepts one under this name
tiles.mkdir(parents=True)
metadata = [f"x_resolution: {TILE}", f"y_resolution: {TILE}"]
for start, end in zip(starts, np.r_[starts[1:], len(cloud)]):
    x, y = ix[start] * TILE, iy[start] * TILE
    name = f"{x}_{y}.pcd"
    with open(tiles / name, "wb") as f:
        f.write(("# .PCD v0.7 - Point Cloud Data file format\nVERSION 0.7\nFIELDS x y z intensity\n"
                 "SIZE 4 4 4 4\nTYPE F F F F\nCOUNT 1 1 1 1\n"
                 f"WIDTH {end - start}\nHEIGHT 1\nVIEWPOINT 0 0 0 1 0 0 0\n"
                 f"POINTS {end - start}\nDATA binary\n").encode())
        cloud[start:end].tofile(f)
    metadata.append(f"{name}: [{x}, {y}]")
(out / "pointcloud_map_metadata.yaml").write_text("\n".join(metadata) + "\n")
for name in ("lanelet2_map.osm", "map_projector_info.yaml"):
    shutil.copy(source / name, out / name)
print(f"{len(points)} points -> {len(cloud)} in {len(starts)} tiles of {TILE} m")
