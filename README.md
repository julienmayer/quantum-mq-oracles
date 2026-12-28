# Reversible oracles for binary quadratic systems

An independent, post-PFEE educational demonstration of two reversible circuit designs for checking solutions of small systems of multivariate quadratic (MQ) equations over GF(2).

## Background

This demo is inspired by a co-authored engineering research project (PFEE) completed by Julien Mayer and a collaborator at EPITA, in collaboration with LIP6 in 2023. The project studied quantum circuits related to solving binary MQ systems.

Scientific reference: P. Schwabe and B. Westerbaan, [*Solving Binary MQ with Grover's Algorithm*](https://eprint.iacr.org/2019/151).

This demonstration was prepared with AI assistance after the original research project. This repository contains newly written educational code and synthetic problems, not the original PFEE sources, external reference implementations, reports or slides. The circuit designs illustrate the general concepts of storing a flag per equation and counting satisfied equations. No claim is made that they reproduce the paper's optimized circuit constructions or historical project results.

## What the circuits do

Each equation is a sum modulo 2 of constant, linear and quadratic terms. It is satisfied when its value is zero. Both circuits implement the same reversible Boolean operation:

```text
|x>|b>|0...0> -> |x>|b XOR all_equations_satisfied(x)>|0...0>
```

- **Flag oracle:** computes a Boolean flag for each equation, checks whether all flags are true, then erases the flags.
- **Counter oracle:** reuses a temporary flag and increments a binary counter for each satisfied equation. It checks whether the count equals the number of equations, then reverses the computation.

These are Boolean marking oracles, not an implementation of the complete Grover search algorithm. Classical exhaustive enumeration and statevector simulation check their behavior on tiny problems. They are not quantum speedup demonstrations, hardware experiments or resource-estimation benchmarks.

## Run locally

Tested with Python 3.12 and Qiskit 0.45.3.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python mq_demo.py
python -m unittest discover -s tests -v
```

The example system is:

```text
x0*x1 + x2 = 0
x0 + x1 + 1 = 0
```

Its two solutions, written in variable order x0, x1, x2, are (0, 1, 0) and (1, 0, 0).

## Implementation and tests

- `mq_demo.py` contains the GF(2) reference evaluator, two circuit builders and the example.
- `tests/test_mq_demo.py` compares the circuits to exhaustive classical evaluation for each basis input and both result-bit values. The checks verify that the input and scratch registers are restored, the result is correct, and no phase is introduced. Cases include constants, contradictory equations, XOR cancellation and counter-width boundaries.

The Boolean evaluator accepts square-free monomials of degree at most two, representing them as tuples of zero-based variable indices; the empty tuple is the constant one. Repeated terms cancel under XOR. The simulator is deliberately intended for small examples: statevector memory grows exponentially with the number of qubits.
