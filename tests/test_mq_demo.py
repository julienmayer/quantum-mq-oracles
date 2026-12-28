import unittest
from itertools import product

from qiskit.quantum_info import Statevector

from mq_demo import EXAMPLE, counter_oracle, evaluate, flag_oracle, solutions


class OracleTests(unittest.TestCase):
    def assert_oracle(self, n, system):
        expected = solutions(n, system)
        for build in (flag_oracle, counter_oracle):
            circuit = build(n, system)
            for bits in product((0, 1), repeat=n):
                for output in (0, 1):
                    with self.subTest(oracle=build.__name__, bits=bits, output=output):
                        entry = sum(bit << i for i, bit in enumerate(bits)) | (output << n)
                        target = entry ^ ((bits in expected) << n)
                        final = Statevector.from_int(entry, 2 ** circuit.num_qubits).evolve(circuit)
                        # Confirms input and workspace are restored and no relative phase
                        # is introduced on each basis vector.
                        self.assertAlmostEqual(final.data[target].real, 1.0, places=10)
                        self.assertAlmostEqual(final.data[target].imag, 0.0, places=10)

    def test_example(self):
        self.assertEqual(solutions(3, EXAMPLE), {(0, 1, 0), (1, 0, 0)})
        self.assert_oracle(3, EXAMPLE)

    def test_constants_and_empty_equation(self):
        self.assert_oracle(1, ((),))
        self.assert_oracle(1, (((),),))

    def test_counter_width_power_of_two(self):
        self.assert_oracle(2, ((), (), (), ()))
        self.assert_oracle(2, ((), (), (), ((0, 1),)))

    def test_counter_width_not_power_of_two(self):
        self.assert_oracle(2, ((), ((0,),), ((1,), ())))

    def test_xor_cancellation(self):
        self.assertEqual(evaluate(((0,), (0,), ()), (1,)), 1)
        self.assert_oracle(2, (((0,), (0,), (0, 1), ()),))

    def test_invalid_inputs(self):
        for build in (flag_oracle, counter_oracle):
            for n, system in ((0, ((),)), (2, ()), (1, (((1,),),)), (2, (((0, 0),),))):
                with self.assertRaises(ValueError):
                    build(n, system)


if __name__ == "__main__":
    unittest.main()
