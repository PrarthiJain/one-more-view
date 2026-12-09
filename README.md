# One More View

**Two different objects can cast exactly the same X-rays. Which angle should you measure to tell them apart?**

![Three stages of the same scan planning problem, showing two witnesses and cell occupancy](preview.gif)

In this synthetic inspection problem, every row and column of a 5 × 5 tile contains two filled cells. **2,040 objects** fit those ten readings. One More View returns two concrete witnesses that disagree in **20 of 25 cells**. It then scores six possible next measurements. For the hidden tile in the demo, a 45° exposure leaves 18 possibilities. A recommended −26.6° exposure identifies the object in one shot.

**[Open the interactive scan planner](https://sejain-lgtm.github.io/one-more-view/demo.html)** or download [demo.html](demo.html) to run it offline. Pick different scans and compare their outcomes. This offline replay contains precomputed branches for one fixed object. The Python solver and Runpod endpoint accept new measurements.

## From paper to endpoint

Hajdu and Tijdeman’s [Algebraic aspects of discrete tomography (2001)](https://doi.org/10.1515/crll.2001.037) studies switching components, differences between images that leave measured line sums unchanged. This project uses direct enumeration to turn that ambiguity into an acquisition decision. It supplies concrete counterexamples, per-cell occupancy probabilities, and a recommendation that can be tested with the next exposure.

For each possible view, group all surviving objects by their predicted detector readings. With a uniform prior over the survivors, a group of size k is observed with probability k/N and leaves k objects. Minimize the sum of squared group sizes divided by N. This is exact for the finite menu. The computation uses no knowledge of the hidden tile.

| Additional view | Expected objects left | Worst case | Distinct detector readings |
|---|---:|---:|---:|
| −26.6° | 2.17 | 8 | 1,300 |
| +45° | 7.97 | 38 | 478 |

Four views tie for best expected score on the symmetric initial measurements. The table lists one of them. The first two projections leave 2,040 candidates out of 33,554,432 possible binary tiles.

## Run locally

Use Python 3.11+ in a virtual environment.

```sh
python -m pip install numpy
python demo.py sample.json
python verify.py
```

The independent verification enumerates all 512 possible 3 × 3 tiles and checks all 328 distinct row/column observation pairs, cell probabilities, witness feasibility and angle scores. An impossible observation must return zero solutions.

## Run on Runpod

The project uses a Runpod Serverless CPU queue. A request contains the grid size and the line sums already measured. A worker enumerates row-compatible objects, filters the remaining projections, scores every available angle and returns a JSON decision. One worker handles these bounded integer jobs and scales to zero. The [recorded Runpod response](runpod-result.json) contains the result of a real call for [sample.json](sample.json).

```sh
python -m pip install runpod==2.4.1 numpy
# Authenticate with rp login or set RUNPOD_API_KEY in your environment.
rp flash deploy
python demo.py --remote sample.json
```

A scan direction is the primitive integer pair [dx, dy]. Detector bins follow increasing dx*y − dy*x. For the vertical direction [0,1], this orders columns from right to left. Horizontal and vertical scans are required. For a new problem, edit sample.json or pass another file. All returned probabilities assume equally likely consistent tiles.

## Scope and provenance

The model uses noiseless, exactly aligned binary grids of size 3 to 5. Real X-ray systems have noise, blur and other effects outside this model. Oblique views can have more detector bins. The objective weights each exposure equally, without charging per bin. The demo generator includes the ground truth only to synthesize measured readings. No dataset, pretrained model or prior personal code was used. The solver, cloud integration and demonstration were created for this hackathon with AI coding assistance.

**Entrant and submission contact:** Prarthi Jain · prarujain15@gmail.com
