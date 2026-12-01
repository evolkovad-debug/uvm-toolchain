"""Тесты тестовой задачи (этап 5): сдвиг вправо двух векторов."""

import contextlib
import io
import os
import tempfile
import unittest
from xml.dom import minidom

from src import vm_cli
from tests.test_vm import compile_text, run_text

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples")
FIRST = 100
SECOND = 110
LENGTH = 5
CASES = {
    "vectors_1.json": (
        [256, 1024, 7, 100, 65535],
        [4, 3, 1, 2, 8],
        [16, 128, 3, 25, 255],
    ),
    "vectors_2.json": (
        [1, 2, 4, 8, 16],
        [0, 1, 2, 3, 4],
        [1, 1, 1, 1, 1],
    ),
    "vectors_3.json": (
        [1000000, 500, 33, 1048576, 12345],
        [10, 5, 0, 20, 3],
        [976, 15, 33, 1, 1543],
    ),
}


def read_example(name):
    """Прочитать текст программы из папки examples."""
    with open(os.path.join(EXAMPLES, name), encoding="utf-8") as handle:
        return handle.read()


class VectorTests(unittest.TestCase):
    """Проверка памяти после выполнения трёх примеров."""

    def test_first_vector_is_result(self):
        """Первый вектор заменён результатом сдвига."""
        for name, (_, _, result) in CASES.items():
            machine = run_text(read_example(name))
            self.assertEqual(machine.data[FIRST:FIRST + LENGTH], result, name)

    def test_second_vector_unchanged(self):
        """Второй вектор остался прежним."""
        for name, (_, second, _) in CASES.items():
            machine = run_text(read_example(name))
            self.assertEqual(
                machine.data[SECOND:SECOND + LENGTH], second, name
            )

    def test_results_match_python_shift(self):
        """Ожидаемые результаты совпадают с операцией >> в Python."""
        for first, second, result in CASES.values():
            expected = [a >> b for a, b in zip(first, second)]
            self.assertEqual(result, expected)

    def test_instruction_count(self):
        """10 записей по 3 команды и 5 сдвигов по 3 команды."""
        machine = run_text(read_example("vectors_1.json"))
        self.assertEqual(machine.executed, 45)


class DumpTests(unittest.TestCase):
    """Проверка дампа памяти через командную строку."""

    def test_dump_contains_result(self):
        """В XML-дампе диапазона первого вектора лежит результат."""
        name = "vectors_3.json"
        binary = compile_text(read_example(name))
        with tempfile.TemporaryDirectory() as folder:
            program = os.path.join(folder, "program.bin")
            target = os.path.join(folder, "dump.xml")
            with open(program, "wb") as handle:
                handle.write(binary)
            argv = [program, target, "--range", "100:104"]
            with contextlib.redirect_stdout(io.StringIO()):
                code = vm_cli.main(argv)
            root = minidom.parse(target).documentElement
        values = [
            int(cell.firstChild.data)
            for cell in root.getElementsByTagName("cell")
        ]
        self.assertEqual(code, vm_cli.EXIT_OK)
        self.assertEqual(values, CASES[name][2])


if __name__ == "__main__":
    unittest.main()
