"""Hand-authored synthetic fixture. No avatar, atlas or editor required."""


def synthetic():
    spec = {
        "format": "hair-v1",
        "prefix": "",
        "drivers": [
            {
                "id": "outside",
                "range": [42, 347],
                "path": [[0, 26], [300, 32]],
                "response": [1.83, 0.57, 54, 24, -0.8],
            },
            {
                "id": "centre",
                "range": [53, 350],
                "path": [[0, 90], [300, 90]],
                "response": [2.23, 0.7, 36, 22, 0],
            },
            {
                "id": "inside",
                "range": [58, 347],
                "path": [[0, 142], [300, 140]],
                "response": [2.4, 0.65, 46, 19, 0.78],
            },
            {"id": "flyaway", "range": [0, 1], "response": [1.49, 0.53, 67, 22, -1]},
            {"id": "ringlet", "range": [0, 1], "response": [2.58, 0.44, 60, 24, 1]},
        ],
        "panels": [
            {
                "mesh": "sample",
                "sheet": [176, 368],
                "guides": ["outside", "centre", "inside"],
                "grid": [12, 23],
                "wisps": [
                    {
                        "driver": "flyaway",
                        "curve": [
                            [41, 30, 3, 45, 21, 2],
                            [13, 192, 9, 38, 195, 9],
                            [-55, 297, 0.4, 24, 310, 4],
                        ],
                    },
                    {
                        "driver": "ringlet",
                        "over": True,
                        "rim": [88, 22, 2],
                        "curve": [
                            [124, 45, 6, 121, 49, 6],
                            [133, 218, 22, 136, 224, 20],
                            [193, 326, 14, 145, 315, 14],
                            [243, 307, 0.6, 147, 351, 3],
                        ],
                    },
                ],
            }
        ],
    }
    sample = {
        "prefix": "",
        "info": {"PixelsPerUnit": 400},
        "geo": [
            {
                "n": "sample",
                "tex": 0,
                "z": 1,
                "v": [-0.22, 0.46, 0.22, 0.46, -0.22, -0.46, 0.22, -0.46],
                "uv": [0, 1, 1, 1, 0, 0, 1, 0],
                "tri": [0, 2, 1, 1, 2, 3],
                "masks": [],
            }
        ],
    }
    return spec, sample
