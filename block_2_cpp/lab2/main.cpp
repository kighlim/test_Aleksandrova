// ============================================================================
// Лабораторная работа № 2. Тестирование методами «белого ящика»
// Вариант 1.
// y = a*x^2 + b,              при x + 2 < 0 и b != 0
// y = (x - a) / (x - c),      при x + 2 > 0 и c != 0
// y = 10 * x / (c - 4),       в остальных случаях
//
// Запуск:
//   lab2            — автоматический прогон тестовых наборов C0, C1, C2
//   lab2 --interactive — ввод x, a, b, c с клавиатуры
// ============================================================================
#include <cmath>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

#ifdef _WIN32
#include <windows.h>
#endif

// Узлы потокового графа помечены комментариями N1..N7.
double calcY(double x, double a, double b, double c) {
    double y;
    // N1: вход в функцию (получены x, a, b, c)
    if (x + 2 < 0 && b != 0) {          // N2: предикатный узел (условие 1)
        y = a * x * x + b;              // N3: ветвь 1
    } else if (x + 2 > 0 && c != 0) {   // N4: предикатный узел (условие 2)
        y = (x - a) / (x - c);          // N5: ветвь 2
    } else {
        y = 10.0 * x / (c - 4);         // N6: ветвь 3 («в остальных случаях»)
    }
    return y;                           // N7: выход из функции
}

static bool approx(double u, double v) {
    return std::fabs(u - v) < 1e-9;
}

struct TestCase {
    std::string set;    // набор: C0 / C1 / C2
    std::string name;   // обозначение теста
    std::string path;   // путь в потоковом графе
    double x, a, b, c;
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
        double x, a, b, c;
        std::cout << "Введите x a b c через пробел: ";
        if (!(std::cin >> x >> a >> b >> c)) {
            std::cerr << "Ошибка ввода\n";
            return 2;
        }
        std::cout << std::fixed << std::setprecision(4) << "y = " << calcY(x, a, b, c) << "\n";
        return 0;
    }

    const std::vector<TestCase> tests = {
        // --- Набор C0 (покрытие операторов): по одному тесту на каждую ветвь ---
        {"C0", "T1", "1-2-3-7", -3.0, 2.0, 5.0, 1.0, 23.0},
        {"C0", "T2", "1-2-4-5-7", 2.0, 1.0, 0.0, 5.0, (2.0 - 1.0) / (2.0 - 5.0)},
        {"C0", "T3", "1-2-4-6-7", -2.0, 1.0, 1.0, 2.0, 10.0},

        // --- Набор C1 (покрытие ветвей и подусловий составных предикатов) ---
        {"C1", "T1", "1-2-3-7", -3.0, 2.0, 5.0, 1.0, 23.0},
        {"C1", "T2", "1-2-4-5-7", 2.0, 1.0, 0.0, 5.0, (2.0 - 1.0) / (2.0 - 5.0)},
        {"C1", "T3", "1-2-4-6-7", -2.0, 1.0, 1.0, 2.0, 10.0},
        {"C1", "T4", "1-2-4-6-7", -5.0, 1.0, 0.0, 2.0, 25.0},   // x+2<0, но b=0
        {"C1", "T5", "1-2-4-6-7", 3.0, 1.0, 1.0, 0.0, -7.5},    // x+2>0, но c=0

        // --- Набор C2 (покрытие путей): все исполнимые пути ---
        {"C2", "P1", "1-2-3-7", -3.0, 2.0, 5.0, 1.0, 23.0},
        {"C2", "P2", "1-2-4-5-7", 2.0, 1.0, 0.0, 5.0, (2.0 - 1.0) / (2.0 - 5.0)},
        {"C2", "P3", "1-2-4-6-7", -2.0, 1.0, 1.0, 2.0, 10.0},
    };

    const std::string titles[3] = {
        "Набор C0 — покрытие операторов (команд)",
        "Набор C1 — покрытие ветвей и подусловий",
        "Набор C2 — покрытие путей"
    };
    const std::string sets[3] = {"C0", "C1", "C2"};

    int total = 0, passed = 0;
    for (int s = 0; s < 3; ++s) {
        std::cout << "\n=== " << titles[s] << " ===\n";
        std::cout << std::left << std::setw(6) << "Test" << std::setw(14) << "Path"
                  << std::setw(8) << "x" << std::setw(8) << "a" << std::setw(8) << "b"
                  << std::setw(8) << "c" << std::setw(14) << "Expected" << std::setw(14)
                  << "Got" << "Result\n";
        for (const auto& t : tests) {
            if (t.set != sets[s]) continue;
            double y = calcY(t.x, t.a, t.b, t.c);
            bool ok = approx(y, t.expected);
            ++total;
            if (ok) ++passed;
            std::cout << std::left << std::setw(6) << t.name << std::setw(14) << t.path
                      << std::setw(8) << std::fixed << std::setprecision(2) << t.x
                      << std::setw(8) << t.a << std::setw(8) << t.b << std::setw(8) << t.c
                      << std::setw(14) << std::setprecision(4) << t.expected
                      << std::setw(14) << y << (ok ? "PASS" : "FAIL") << "\n";
        }
    }
    std::cout << "\nИтог: пройдено " << passed << " из " << total << " тестов.\n";
    return (passed == total) ? 0 : 1;
}
