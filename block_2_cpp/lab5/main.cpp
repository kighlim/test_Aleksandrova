// ============================================================================
// Лабораторная работа № 5. «Чёрный ящик»: диаграмма причинно-следственных
// связей и таблица решений с ограниченным входом.
// Вариант 1: решить биквадратное уравнение a*x^4 + b*x^2 + c = 0.
//
// Метод: подстановка t = x^2 (t >= 0) -> a*t^2 + b*t + c = 0.
// Для каждого t: t > 0 => x = ±sqrt(t); t = 0 => x = 0; t < 0 => корней нет.
// Правила R1..R13 таблицы решений — см. защита.md.
//
// Запуск:
//   lab5               — автоматический прогон тестов по правилам R1..R13
//   lab5 --interactive — ввод a, b, c с клавиатуры
// ============================================================================
#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

#ifdef _WIN32
#include <windows.h>
#endif

struct BiResult {
    std::string kind;          // infinite / none / roots
    std::vector<double> roots; // отсортированные уникальные корни
    std::string text;
};

static std::string fmt(double v) {
    std::ostringstream os;
    os << std::fixed << std::setprecision(4) << v;
    std::string s = os.str();
    while (s.size() > 1 && s.back() == '0') s.pop_back();
    if (!s.empty() && s.back() == '.') s.pop_back();
    return s;
}

static std::string rootsText(const std::vector<double>& r) {
    if (r.empty()) return "корней нет";
    std::string s = "x = " + fmt(r[0]);
    for (size_t i = 1; i < r.size(); ++i) s += "; x = " + fmt(r[i]);
    return s;
}

BiResult solveBiquadratic(double a, double b, double c) {
    BiResult res;
    const double eps = 1e-12;

    auto addRoot = [&res](double x) {
        for (double r : res.roots) {
            if (std::fabs(r - x) < 1e-9) return; // без дублей
        }
        res.roots.push_back(x);
    };

    // a = 0: уравнение вырождается в b*x^2 + c = 0
    if (std::fabs(a) < eps) {
        if (std::fabs(b) < eps) {
            if (std::fabs(c) < eps) {
                res.kind = "infinite";
                res.text = "бесконечно много решений (0 = 0)";
            } else {
                res.kind = "none";
                res.text = "нет решений";
            }
            return res;
        }
        double x2 = -c / b;
        if (x2 > eps) {
            addRoot(-std::sqrt(x2));
            addRoot(std::sqrt(x2));
        } else if (std::fabs(x2) <= eps) {
            addRoot(0.0);
        }
        std::sort(res.roots.begin(), res.roots.end());
        res.kind = res.roots.empty() ? "none" : "roots";
        res.text = res.roots.empty() ? "нет действительных корней" : rootsText(res.roots);
        return res;
    }

    // a != 0: квадратное уравнение относительно t = x^2
    double D = b * b - 4.0 * a * c;
    if (D < -eps) {
        res.kind = "none";
        res.text = "D = " + fmt(D) + " < 0, нет действительных корней";
        return res;
    }

    std::vector<double> ts;
    if (std::fabs(D) <= eps) {
        ts.push_back(-b / (2.0 * a));
    } else {
        double s = std::sqrt(D);
        ts.push_back((-b - s) / (2.0 * a));
        ts.push_back((-b + s) / (2.0 * a));
    }

    for (double t : ts) {
        if (t > eps) {
            addRoot(-std::sqrt(t));
            addRoot(std::sqrt(t));
        } else if (std::fabs(t) <= eps) {
            addRoot(0.0);
        }
        // t < 0: x^2 = t не имеет действительных корней
    }
    std::sort(res.roots.begin(), res.roots.end());
    res.kind = res.roots.empty() ? "none" : "roots";
    res.text = res.roots.empty() ? "нет действительных корней" : rootsText(res.roots);
    return res;
}

struct TestCase {
    std::string rule;        // правило таблицы решений R1..R13
    double a, b, c;
    std::string expectedKind;
    std::vector<double> expectedRoots;
};

static bool rootsEqual(std::vector<double> x, const std::vector<double>& y) {
    if (x.size() != y.size()) return false;
    std::sort(x.begin(), x.end());
    for (size_t i = 0; i < x.size(); ++i) {
        if (std::fabs(x[i] - y[i]) > 1e-7) return false;
    }
    return true;
}

int main(int argc, char* argv[]) {
#ifdef _WIN32
    SetConsoleOutputCP(CP_UTF8);
#endif
    bool interactive = false;
    for (int i = 1; i < argc; ++i) {
        if (std::string(argv[i]) == "--interactive") interactive = true;
    }

    if (interactive) {
        double a, b, c;
        std::cout << "Введите a b c через пробел: ";
        if (!(std::cin >> a >> b >> c)) {
            std::cerr << "Ошибка ввода\n";
            return 2;
        }
        BiResult r = solveBiquadratic(a, b, c);
        std::cout << r.text << "\n";
        return 0;
    }

    const double s2 = 1.4142135623730951;
    const double s3 = 1.7320508075688772;
    const std::vector<TestCase> tests = {
        {"R1",  0.0, 0.0, 0.0, "infinite", {}},
        {"R2",  0.0, 0.0, 5.0, "none", {}},
        {"R3",  0.0, 2.0, 0.0, "roots", {0.0}},
        {"R4",  0.0, 2.0, -8.0, "roots", {-2.0, 2.0}},          // x^2 = 4
        {"R5",  0.0, 2.0, 8.0, "none", {}},                     // x^2 = -4
        {"R6",  1.0, 0.0, 5.0, "none", {}},                     // D = -20
        {"R7",  1.0, -4.0, 4.0, "roots", {-s2, s2}},            // D = 0, t = 2
        {"R8",  1.0, 0.0, 0.0, "roots", {0.0}},                 // t = 0
        {"R9",  1.0, 2.0, 1.0, "none", {}},                     // D = 0, t = -1
        {"R10", 1.0, -5.0, 4.0, "roots", {-2.0, -1.0, 1.0, 2.0}}, // t = 4 и 1
        {"R11", 1.0, -3.0, 0.0, "roots", {-s3, 0.0, s3}},       // t = 3 и 0
        {"R12", 1.0, 0.0, -4.0, "roots", {-s2, s2}},            // t = 2 и -2
        {"R13", 1.0, 5.0, 4.0, "none", {}},                     // t = -1 и -4
    };

    std::cout << "=== ЛР 5. Биквадратное уравнение a*x^4 + b*x^2 + c = 0 ===\n";
    std::cout << std::left << std::setw(6) << "Rule" << std::setw(8) << "a" << std::setw(8)
              << "b" << std::setw(8) << "c" << std::setw(48) << "Result" << "Check\n";
    int passed = 0;
    for (const auto& t : tests) {
        BiResult r = solveBiquadratic(t.a, t.b, t.c);
        bool ok = (r.kind == t.expectedKind) && rootsEqual(r.roots, t.expectedRoots);
        if (ok) ++passed;
        std::cout << std::left << std::setw(6) << t.rule
                  << std::setw(8) << std::fixed << std::setprecision(1) << t.a
                  << std::setw(8) << t.b << std::setw(8) << t.c
                  << std::setw(48) << r.text << (ok ? "PASS" : "FAIL") << "\n";
    }
    std::cout << "\nИтог: пройдено " << passed << " из " << tests.size() << " тестов.\n";
    return (passed == static_cast<int>(tests.size())) ? 0 : 1;
}
