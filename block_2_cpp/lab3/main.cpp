// ============================================================================
// Лабораторная работа № 3. Управляющий потоковый граф (метод базового пути)
// Вариант 1: в одномерном динамическом массиве из n элементов вычислить
// сумму элементов, расположенных после минимального элемента.
//
// Узлы потокового графа помечены комментариями N1..N16 (см. защита.md).
// Запуск:
//   lab3               — автоматический прогон тестовых наборов (базовые пути)
//   lab3 --interactive — ввод n и элементов массива с клавиатуры
// ============================================================================
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

#ifdef _WIN32
#include <windows.h>
#endif

// N1..N16 — нумерация узлов управляющего потокового графа.
double sumAfterMin(const std::vector<double>& a) {
    int n = static_cast<int>(a.size());     // N1: n = число элементов
    if (n == 0) {                           // N2: пустой массив?
        return 0.0;                         // N3: сумма = 0
    }
    int minIdx = 0;                         // N4: индекс минимального элемента
    int i = 1;                              // N5: инициализация цикла поиска минимума
    while (i < n) {                         // N6: условие цикла поиска минимума
        if (a[i] < a[minIdx]) {             // N7: найден новый минимум?
            minIdx = i;                     // N8: обновить индекс минимума
        }
        ++i;                                // N9: переход к следующему элементу
    }
    double sum = 0.0;                       // N10: сумма элементов после минимума
    i = minIdx + 1;                         // N11: старт с элемента после минимального
    while (i < n) {                         // N12: условие цикла суммирования
        sum += a[i];                        // N13: добавить элемент
        ++i;                                // N14: переход к следующему элементу
    }
    return sum;                             // N15: вернуть сумму
}                                           // N16: конец функции

static std::string arrToString(const std::vector<double>& a) {
    std::string s = "[";
    for (size_t i = 0; i < a.size(); ++i) {
        if (i) s += ", ";
        s += std::to_string(static_cast<int>(a[i]));
    }
    return s + "]";
}

struct TestCase {
    std::string name;
    std::string path;
    std::vector<double> arr;
    double expected;
};

int main(int argc, char* argv[]) {
#ifdef _WIN32
    SetConsoleOutputCP(CP_UTF8);
#endif
    bool interactive = false;
    for (int i = 1; i < argc; ++i) {
        if (std::string(argv[i]) == "--interactive") interactive = true;
    }

    if (interactive) {
        int n;
        std::cout << "Введите n: ";
        if (!(std::cin >> n) || n < 0) {
            std::cerr << "Некорректное n\n";
            return 2;
        }
        std::vector<double> a(n);
        std::cout << "Введите " << n << " элементов: ";
        for (int i = 0; i < n; ++i) std::cin >> a[i];
        std::cout << std::fixed << std::setprecision(2)
                  << "Сумма элементов после минимального = " << sumAfterMin(a) << "\n";
        return 0;
    }

    const std::vector<TestCase> tests = {
        // Базовое множество независимых путей P1..P5
        {"P1", "1-2-3-16", {}, 0.0},
        {"P2", "1-2-4-5-6-10-11-12-15-16", {7.0}, 0.0},
        {"P3", "1-2-4-5-6-7-9-6-10-11-12-13-14-12-15-16", {1.0, 2.0}, 2.0},
        {"P4", "1-2-4-5-6-7-8-9-6-10-11-12-15-16", {5.0, 2.0}, 0.0},
        {"P5", "1-2-4-5-6-7-8-9-6-7-9-6-10-11-12-13-14-12-15-16", {3.0, 1.0, 2.0}, 2.0},
        // Дополнительные проверки
        {"T6", "1-2-4-5-6-7-8-9-6-7-9-6-10-11-12-13-14-12-15-16", {4.0, -1.0, 7.0, 2.0}, 9.0},
        {"T7", "1-2-4-5-6-7-9-6-7-9-6-10-11-12-13-14-12-13-14-12-15-16", {2.0, 2.0, 2.0}, 4.0},
    };

    std::cout << "=== ЛР 3. Сумма элементов массива после минимального элемента ===\n";
    std::cout << std::left << std::setw(4) << "Test" << std::setw(56) << "Path"
              << std::setw(20) << "Array" << std::setw(10) << "Expected"
              << std::setw(10) << "Got" << "Result\n";
    int passed = 0;
    for (const auto& t : tests) {
        double got = sumAfterMin(t.arr);
        bool ok = std::fabs(got - t.expected) < 1e-9;
        if (ok) ++passed;
        std::cout << std::left << std::setw(4) << t.name << std::setw(56) << t.path
                  << std::setw(20) << arrToString(t.arr)
                  << std::setw(10) << std::fixed << std::setprecision(2) << t.expected
                  << std::setw(10) << got << (ok ? "PASS" : "FAIL") << "\n";
    }
    std::cout << "\nИтог: пройдено " << passed << " из " << tests.size() << " тестов.\n";
    return (passed == static_cast<int>(tests.size())) ? 0 : 1;
}
