"""Small reversible circuits for Boolean quadratic systems over GF(2)."""

from itertools import product

from qiskit import QuantumCircuit, QuantumRegister
from qiskit.quantum_info import Statevector

# Each equation is a tuple of monomials; () is the constant 1.
# Variables within a monomial are distinct; all sums are XORs.
Equation = tuple[tuple[int, ...], ...]
System = tuple[Equation, ...]


def evaluate(equation: Equation, bits: tuple[int, ...]) -> int:
    result = 0
    for term in equation:
        result ^= int(all(bits[i] for i in term))
    return result


def solutions(n: int, system: System) -> set[tuple[int, ...]]:
    return {
        bits for bits in product((0, 1), repeat=n)
        if all(evaluate(eq, bits) == 0 for eq in system)
    }


def _validate(n: int, system: System) -> None:
    if n < 1 or not system:
        raise ValueError("Use at least one variable and one equation")
    for equation in system:
        for term in equation:
            if len(term) > 2 or len(set(term)) != len(term):
                raise ValueError("Only square-free monomials of degree <= 2 are supported")
            if any(not 0 <= i < n for i in term):
                raise ValueError("Variable index is outside the input register")


def _toggle_satisfied(circuit, x, target, equation: Equation) -> None:
    """XOR 1 into target exactly when the equation evaluates to zero."""
    circuit.x(target)
    for term in equation:
        if len(term) == 0:
            circuit.x(target)
        elif len(term) == 1:
            circuit.cx(x[term[0]], target)
        else:
            circuit.ccx(x[term[0]], x[term[1]], target)


def flag_oracle(n: int, system: System) -> QuantumCircuit:
    """Compute one flag per equation, toggle result if all flags are one, uncompute."""
    _validate(n, system)
    x = QuantumRegister(n, "x")
    result = QuantumRegister(1, "result")
    flags = QuantumRegister(len(system), "flags")
    circuit = QuantumCircuit(x, result, flags, name="flag_oracle")
    for i, equation in enumerate(system):
        _toggle_satisfied(circuit, x, flags[i], equation)
    circuit.mcx(list(flags), result[0])
    for i, equation in enumerate(system):
        _toggle_satisfied(circuit, x, flags[i], equation)
    return circuit


def _increment(circuit, register, control) -> None:
    """Controlled modular increment, least significant bit at index 0."""
    # Test lower bits before they are changed.
    for i in reversed(range(1, len(register))):
        circuit.mcx([control, *register[:i]], register[i])
    circuit.cx(control, register[0])


def counter_oracle(n: int, system: System) -> QuantumCircuit:
    """Count satisfied equations in binary and compare with their total."""
    _validate(n, system)
    x = QuantumRegister(n, "x")
    result = QuantumRegister(1, "result")
    count = QuantumRegister(len(system).bit_length(), "count")
    flag = QuantumRegister(1, "flag")
    compute = QuantumCircuit(x, result, count, flag)
    for equation in system:
        _toggle_satisfied(compute, x, flag[0], equation)
        _increment(compute, count, flag[0])
        _toggle_satisfied(compute, x, flag[0], equation)

    circuit = QuantumCircuit(x, result, count, flag, name="counter_oracle")
    circuit.compose(compute, inplace=True)
    zeros = [i for i in range(len(count)) if not (len(system) >> i) & 1]
    for i in zeros:
        circuit.x(count[i])
    circuit.mcx(list(count), result[0])
    for i in zeros:
        circuit.x(count[i])
    circuit.compose(compute.inverse(), inplace=True)
    return circuit


# x0*x1 + x2 = 0; x0 + x1 + 1 = 0
EXAMPLE: System = (((0, 1), (2,)), ((0,), (1,), ()))


def simulate(circuit: QuantumCircuit) -> set[tuple[int, ...]]:
    """Enumerate marked basis inputs using exact statevector simulation."""
    n = len(circuit.qregs[0])
    marked = set()
    for bits in product((0, 1), repeat=n):
        basis = sum(bit << i for i, bit in enumerate(bits))
        state = Statevector.from_int(basis, 2 ** circuit.num_qubits).evolve(circuit)
        marked_index = basis | (1 << n)
        if abs(state.data[marked_index]) > 1 - 1e-10:
            marked.add(bits)
    return marked


if __name__ == "__main__":
    expected = solutions(3, EXAMPLE)
    print("Classical solutions:", sorted(expected))
    for build in (flag_oracle, counter_oracle):
        circuit = build(3, EXAMPLE)
        observed = simulate(circuit)
        assert observed == expected
        print(f"{circuit.name}: {sorted(observed)}")
