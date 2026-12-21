// ============================================================================
// Лабораторная работа № 4. «Чёрный ящик»: классы эквивалентности,
// дерево разбиения области данных, тестирование квадратного уравнения.
// Вариант 1: решить квадратное уравнение a*x^2 + b*x + c = 0.
//
// Классы эквивалентности (листья дерева разбиения):
//   L1: a=0, b=0, c=0   -> бесконечно много решений
//   L2: a=0, b=0, c!=0  -> нет решений
//   L3: a=0, b!=0       -> линейное уравнение, 1 корень x = -c/b
//   L4: a!=0, D<0       -> нет действительных корней
//   L5: a!=0, D=0       -> один корень x = -b/(2a)
//   L6: a!=0, D>0       -> два корня
// где D = b^2 - 4*a*c.
//
// Запуск:
//   lab4               — автоматический прогон тестов (по одному на лист дерева)
//   lab4 --interactive — ввод a, b, c с клавиатуры
// ============================================================================
#include <cmath>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

#ifdef _WIN32
#include <windows.h>
#endif

struct Solution {
    std::string kind;          // "infinite", "none", "one", "two", "linear"
    std::vector<double> roots;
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
    if (r.empty()) return "";
    std::string s = "x = " + fmt(r[0]);
    for (size_t i = 1; i < r.size(); ++i) s += "; x = " + fmt(r[i]);
    return s;
}

Solution solveQuadratic(double a, double b, double c) {
    Solution res;
    const double eps = 1e-12;
    if (std::fabs(a) < eps) {
        if (std::fabs(b) < eps) {
            if (std::fabs(c) < eps) {
                res.kind = "infinite";
                res.text = "бесконечно много решений (0 = 0)";
            } else {
                res.kind = "none";
                res.text = "нет решений";
            }
        } else {
            res.kind = "linear";
            res.roots.push_back(-c / b);
            res.text = "линейное уравнение: " + rootsText(res.roots);
        }
        return res;
    }
    double D = b * b - 4.0 * a * c;
    if (std::fabs(D) < eps) {
        res.kind = "one";
        res.roots.push_back(-b / (2.0 * a));
        res.text = "D = 0, один корень: " + rootsText(res.roots);
    } else if (D < 0) {
        res.kind = "none";
        res.text = "D = " + fmt(D) + " < 0, нет действительных корней";
    } else {
        res.kind = "two";
        double s = std::sqrt(D);
        double x1 = (-b - s) / (2.0 * a);
        double x2 = (-b + s) / (2.0 * a);
        if (x1 > x2) std::swap(x1, x2);
        res.roots = {x1, x2};
        res.text = "D = " + fmt(D) + ", два корня: " + rootsText(res.roots);
    }
    return res;
}

struct TestCase {
    std::string leaf;    // лист дерева разбиения L1..L6
    double a, b, c;
    std::string expectedKind;
    std::vector<double> expectedRoots;
};

static bool rootsEqual(std::vector<double> x, std::vector<double> y) {
    if (x.size() != y.size()) return false;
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
        Solution s = solveQuadratic(a, b, c);
        std::cout << s.text << "\n";
        return 0;
    }

    const std::vector<TestCase> tests = {
        {"L1", 0.0, 0.0, 0.0, "infinite", {}},
        {"L2", 0.0, 0.0, 5.0, "none", {}},
        {"L3", 0.0, 2.0, -8.0, "linear", {4.0}},
        {"L4", 1.0, 0.0, 5.0, "none", {}},            // D = -20 < 0
        {"L5", 1.0, -2.0, 1.0, "one", {1.0}},          // D = 0, x = 1
        {"L6", 1.0, -3.0, 2.0, "two", {1.0, 2.0}},     // D = 1, x = 1; 2
        // Граничные значения: D -> 0 и a -> 0
        {"L6", 1.0, -4.0, 4.0, "one", {2.0}},          // D = 0 (граница)
        {"L3", 0.0, 1.0, -6.0, "linear", {6.0}},
        {"L4", -1.0, 0.0, -4.0, "none", {}},           // a<0, D = -16 < 0
        {"L6", -1.0, 0.0, 4.0, "two", {-2.0, 2.0}},    // a<0, D = 16 > 0
    };

    std::cout << "=== ЛР 4. Квадратное уравнение a*x^2 + b*x + c = 0 ===\n";
    std::cout << std::left << std::setw(6) << "Leaf" << std::setw(8) << "a" << std::setw(8)
              << "b" << std::setw(8) << "c" << std::setw(58) << "Result"
              << "Check\n";
    int passed = 0;
    for (const auto& t : tests) {
        Solution s = solveQuadratic(t.a, t.b, t.c);
        bool ok = (s.kind == t.expectedKind) && rootsEqual(s.roots, t.expectedRoots);
        if (ok) ++passed;
        std::cout << std::left << std::setw(6) << t.leaf
                  << std::setw(8) << std::fixed << std::setprecision(2) << t.a
                  << std::setw(8) << t.b << std::setw(8) << t.c
                  << std::setw(58) << s.text << (ok ? "PASS" : "FAIL") << "\n";
    }
    std::cout << "\nИтог: пройдено " << passed << " из " << tests.size() << " тестов.\n";
    return (passed == static_cast<int>(tests.size())) ? 0 : 1;
}
